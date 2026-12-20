//! Mesh topology diagnostics and conservative Taubin smoothing.
use super::{SculptBudget, SculptError, SculptMesh};
use std::collections::HashMap;
use std::mem::size_of;

#[derive(Debug, Clone, Copy, Default, PartialEq, Eq)]
pub struct TopologyReport {
    pub vertices: usize,
    pub edges: usize,
    pub triangles: usize,
    pub boundary_edges: usize,
    pub manifold_edges: usize,
    pub non_manifold_edges: usize,
    pub degenerate_triangles: usize,
    pub isolated_vertices: usize,
    pub connected_components: usize,
}

fn find_root(parent: &mut [usize], mut i: usize) -> usize {
    while parent[i] != i {
        let grandparent = parent[parent[i]];
        parent[i] = grandparent;
        i = grandparent;
    }
    i
}

fn join(parent: &mut [usize], a: usize, b: usize) {
    let ra = find_root(parent, a);
    let rb = find_root(parent, b);
    if ra != rb {
        parent[rb] = ra;
    }
}

fn edge_key(a: usize, b: usize) -> (usize, usize) {
    if a < b { (a, b) } else { (b, a) }
}

/// Count boundary/manifold/non-manifold edges and connected surface components.
/// Degenerate triangles are reported but excluded from the edge/component graph.
pub fn inspect_topology(
    mesh: &SculptMesh,
    budget: SculptBudget,
) -> Result<TopologyReport, SculptError> {
    mesh.validate(budget)?;
    let mut counts: HashMap<(usize, usize), usize> = HashMap::new();
    let mut parent: Vec<usize> = (0..mesh.positions.len()).collect();
    let mut incident = vec![false; mesh.positions.len()];
    let mut degenerate = 0usize;

    for tri in &mesh.triangles {
        let ids = [tri[0] as usize, tri[1] as usize, tri[2] as usize];
        let a = mesh.positions[ids[0]];
        let b = mesh.positions[ids[1]];
        let c = mesh.positions[ids[2]];
        let ab = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
        let ac = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
        let cross = [
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        ];
        let area2 = cross[0] * cross[0] + cross[1] * cross[1] + cross[2] * cross[2];
        if ids[0] == ids[1] || ids[1] == ids[2] || ids[2] == ids[0] || area2 <= 1.0e-20 {
            degenerate += 1;
            continue;
        }
        for (u, v) in [(ids[0], ids[1]), (ids[1], ids[2]), (ids[2], ids[0])] {
            *counts.entry(edge_key(u, v)).or_insert(0) += 1;
            incident[u] = true;
            incident[v] = true;
            join(&mut parent, u, v);
        }
    }

    let mut report = TopologyReport {
        vertices: mesh.positions.len(),
        edges: counts.len(),
        triangles: mesh.triangles.len(),
        degenerate_triangles: degenerate,
        isolated_vertices: incident.iter().filter(|used| !**used).count(),
        ..TopologyReport::default()
    };
    let mut roots = Vec::new();
    for (i, used) in incident.iter().enumerate() {
        if *used {
            roots.push(find_root(&mut parent, i));
        }
    }
    roots.sort_unstable();
    roots.dedup();
    report.connected_components = roots.len();

    for uses in counts.values() {
        match uses {
            1 => report.boundary_edges += 1,
            2 => report.manifold_edges += 1,
            _ => report.non_manifold_edges += 1,
        }
    }
    Ok(report)
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct TaubinSettings {
    /// Number of lambda/mu pass pairs. Hard-limited to 256.
    pub iterations: usize,
    /// Positive smoothing coefficient, strictly between 0 and 1.
    pub lambda: f32,
    /// Negative compensation coefficient, strictly between -1 and 0.
    pub mu: f32,
    /// Keep vertices on open boundaries fixed.
    pub preserve_boundary: bool,
}

/// Apply non-destructive Taubin smoothing to a derived mesh copy.
/// UVs and topology are retained exactly. This is geometry smoothing, not remeshing.
pub fn taubin_smooth(
    source: &SculptMesh,
    settings: TaubinSettings,
    budget: SculptBudget,
) -> Result<SculptMesh, SculptError> {
    source.validate(budget)?;
    if !settings.lambda.is_finite() || !settings.mu.is_finite() {
        return Err(SculptError::NonFiniteInput("Taubin coefficients"));
    }
    if settings.lambda <= 0.0 || settings.lambda >= 1.0
        || settings.mu <= -1.0 || settings.mu >= 0.0
        || settings.iterations > 256
    {
        return Err(SculptError::InvalidDimensions);
    }

    // Conservative peak estimate includes both mesh copies, two position buffers,
    // a hash edge table, adjacency vectors and their index storage.
    let edge_slots = source.triangles.len().checked_mul(3)
        .ok_or(SculptError::BudgetExceeded("smoothing edge count overflow"))?;
    let mesh_copies = source.storage_bytes()?.checked_mul(2)
        .ok_or(SculptError::BudgetExceeded("smoothing mesh memory overflow"))?;
    let vertex_buffers = source.positions.len().checked_mul(24)
        .ok_or(SculptError::BudgetExceeded("smoothing vertex memory overflow"))?;
    let adjacency_headers = source.positions.len().checked_mul(size_of::<Vec<usize>>())
        .ok_or(SculptError::BudgetExceeded("smoothing adjacency memory overflow"))?;
    let edge_memory = edge_slots.checked_mul(96)
        .ok_or(SculptError::BudgetExceeded("smoothing edge memory overflow"))?;
    let neighbor_memory = edge_slots.checked_mul(2 * size_of::<usize>() * 2)
        .ok_or(SculptError::BudgetExceeded("smoothing neighbor memory overflow"))?;
    let peak = mesh_copies.checked_add(vertex_buffers)
        .and_then(|n| n.checked_add(adjacency_headers))
        .and_then(|n| n.checked_add(edge_memory))
        .and_then(|n| n.checked_add(neighbor_memory))
        .ok_or(SculptError::BudgetExceeded("smoothing peak memory overflow"))?;
    if peak > budget.max_resident_bytes {
        return Err(SculptError::BudgetExceeded("Taubin smoothing peak resident bytes"));
    }

    let mut edge_counts: HashMap<(usize, usize), usize> = HashMap::with_capacity(edge_slots);
    for tri in &source.triangles {
        let ids = [tri[0] as usize, tri[1] as usize, tri[2] as usize];
        let a = source.positions[ids[0]];
        let b = source.positions[ids[1]];
        let c = source.positions[ids[2]];
        let ab = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
        let ac = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
        let cross = [
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        ];
        if ids[0] == ids[1] || ids[1] == ids[2] || ids[2] == ids[0]
            || cross.iter().map(|v| v * v).sum::<f32>() <= 1.0e-20
        {
            continue;
        }
        for (u, v) in [(ids[0], ids[1]), (ids[1], ids[2]), (ids[2], ids[0])] {
            *edge_counts.entry(edge_key(u, v)).or_insert(0) += 1;
        }
    }

    let mut neighbors: Vec<Vec<usize>> = (0..source.positions.len()).map(|_| Vec::new()).collect();
    let mut boundary = vec![false; source.positions.len()];
    for ((a, b), uses) in edge_counts {
        neighbors[a].push(b);
        neighbors[b].push(a);
        if uses == 1 {
            boundary[a] = true;
            boundary[b] = true;
        }
    }
    for list in &mut neighbors {
        list.sort_unstable();
        list.dedup();
    }

    let mut current = source.positions.clone();
    let mut next = vec![[0.0f32; 3]; source.positions.len()];
    let smooth_pass = |input: &[[f32; 3]], output: &mut [[f32; 3]], factor: f32| {
        for i in 0..input.len() {
            if neighbors[i].is_empty() || (settings.preserve_boundary && boundary[i]) {
                output[i] = input[i];
                continue;
            }
            let mut average = [0.0f32; 3];
            for &neighbor in &neighbors[i] {
                for axis in 0..3 {
                    average[axis] += input[neighbor][axis];
                }
            }
            let inv = 1.0 / neighbors[i].len() as f32;
            for axis in 0..3 {
                average[axis] *= inv;
                output[i][axis] = input[i][axis] + factor * (average[axis] - input[i][axis]);
            }
        }
    };

    for _ in 0..settings.iterations {
        smooth_pass(&current, &mut next, settings.lambda);
        std::mem::swap(&mut current, &mut next);
        smooth_pass(&current, &mut next, settings.mu);
        std::mem::swap(&mut current, &mut next);
    }

    let mut output = source.clone();
    output.positions = current;
    Ok(output)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn quad() -> SculptMesh {
        SculptMesh {
            positions: vec![[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [1.0, 1.0, 0.0], [0.0, 1.0, 0.0], [0.5, 0.5, 0.0]],
            triangles: vec![[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]],
            uvs: vec![[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0], [0.5, 0.5]],
        }
    }

    #[test]
    fn topology_reports_boundary_and_components() {
        let report = inspect_topology(&quad(), SculptBudget::default()).unwrap();
        assert_eq!(report.boundary_edges, 4);
        assert_eq!(report.manifold_edges, 4);
        assert_eq!(report.non_manifold_edges, 0);
        assert_eq!(report.connected_components, 1);
        assert_eq!(report.isolated_vertices, 0);
    }

    #[test]
    fn topology_detects_non_manifold_edge() {
        let mesh = SculptMesh {
            positions: vec![[0.0,0.0,0.0], [1.0,0.0,0.0], [0.0,1.0,0.0], [0.0,-1.0,0.0], [0.0,0.0,1.0]],
            triangles: vec![[0,1,2], [1,0,3], [0,1,4]],
            uvs: vec![[0.0,0.0], [1.0,0.0], [0.0,1.0], [1.0,1.0], [0.5,0.5]],
        };
        let report = inspect_topology(&mesh, SculptBudget::default()).unwrap();
        assert_eq!(report.non_manifold_edges, 1);
    }

    #[test]
    fn taubin_smoothing_preserves_source_and_uvs() {
        let source = quad();
        let before = source.clone();
        let output = taubin_smooth(&source, TaubinSettings {
            iterations: 3, lambda: 0.5, mu: -0.53, preserve_boundary: false,
        }, SculptBudget::default()).unwrap();
        assert_eq!(source, before);
        assert_eq!(output.uvs, source.uvs);
        assert_eq!(output.triangles, source.triangles);
        assert!(output.positions[4][0].is_finite());
    }

    #[test]
    fn taubin_can_lock_boundary_vertices() {
        let source = quad();
        let output = taubin_smooth(&source, TaubinSettings {
            iterations: 2, lambda: 0.5, mu: -0.53, preserve_boundary: true,
        }, SculptBudget::default()).unwrap();
        for i in 0..4 {
            assert_eq!(output.positions[i], source.positions[i]);
        }
    }

    #[test]
    fn taubin_rejects_unbounded_iterations() {
        let result = taubin_smooth(&quad(), TaubinSettings {
            iterations: 257, lambda: 0.5, mu: -0.53, preserve_boundary: false,
        }, SculptBudget::default());
        assert!(matches!(result, Err(SculptError::InvalidDimensions)));
    }
}
