//! Watertight, manifold, semantically tagged primitive & procedural generators.
//! All primitives follow Z-up right-handed coordinates with exact outward winding.

use crate::analytic::{AnalyticSurface, SurfaceRef, MIN_ANALYTIC_CURVED_SEGS};
use crate::math::Vec3;
use crate::mesh::PolyMesh;
use smallvec::smallvec;
use std::collections::HashMap;
use std::f64::consts::PI;

/// Axis-aligned box centered at the origin with dimensions (sx, sy, sz).
pub fn make_box(sx: f64, sy: f64, sz: f64, op_id: u32) -> PolyMesh {
    if !sx.is_finite() || !sy.is_finite() || !sz.is_finite() || sx <= 1e-9 || sy <= 1e-9 || sz <= 1e-9 {
        return PolyMesh::new();
    }
    let hx = sx * 0.5;
    let hy = sy * 0.5;
    let hz = sz * 0.5;
    let mut m = PolyMesh::new();
    let v = [
        m.add_vert(Vec3::new(-hx, -hy, -hz)), // 0
        m.add_vert(Vec3::new(hx, -hy, -hz)),  // 1
        m.add_vert(Vec3::new(hx, hy, -hz)),   // 2
        m.add_vert(Vec3::new(-hx, hy, -hz)),  // 3
        m.add_vert(Vec3::new(-hx, -hy, hz)),  // 4
        m.add_vert(Vec3::new(hx, -hy, hz)),   // 5
        m.add_vert(Vec3::new(hx, hy, hz)),    // 6
        m.add_vert(Vec3::new(-hx, hy, hz)),   // 7
    ];
    let s_top = m.add_surface(AnalyticSurface::plane(Vec3::new(0.0, 0.0, hz), Vec3::Z));
    let s_bot = m.add_surface(AnalyticSurface::plane(Vec3::new(0.0, 0.0, -hz), -Vec3::Z));
    let s_front = m.add_surface(AnalyticSurface::plane(Vec3::new(0.0, -hy, 0.0), -Vec3::Y));
    let s_back = m.add_surface(AnalyticSurface::plane(Vec3::new(0.0, hy, 0.0), Vec3::Y));
    let s_left = m.add_surface(AnalyticSurface::plane(Vec3::new(-hx, 0.0, 0.0), -Vec3::X));
    let s_right = m.add_surface(AnalyticSurface::plane(Vec3::new(hx, 0.0, 0.0), Vec3::X));
    let f_top = m.add_face(smallvec![v[4], v[5], v[6], v[7]], op_id, Some("top"));
    let f_bot = m.add_face(smallvec![v[0], v[3], v[2], v[1]], op_id, Some("bottom"));
    let f_front = m.add_face(smallvec![v[0], v[1], v[5], v[4]], op_id, Some("fro
…[1 chars truncated — re-run with head/grep/tail for full output]…
rim().is_empty() {
        return Err("text3d requires non-empty text".into());
    }
    if text.chars().count() > 64 {
        return Err("text3d exceeds maximum of 64 characters".into());
    }
    if !height.is_finite() || !depth.is_finite() || height <= 1e-5 || depth <= 1e-5 {
        return Err("text3d height and depth must be positive".into());
    }
    let glyph = |ch: char| -> [u8; 7] {
        match ch.to_ascii_uppercase() {
            'A' => [0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001],
            'B' => [0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110],
            'C' => [0b01111, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b01111],
            'D' => [0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110],
            'E' => [0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111],
            'F' => [0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000],
            'G' => [0b01111, 0b10000, 0b10000, 0b10111, 0b10001, 0b10001, 0b01110],
            'H' => [0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001],
            'I' => [0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b11111],
            'J' => [0b00111, 0b00010, 0b00010, 0b00010, 0b10010, 0b10010, 0b01100],
            'K' => [0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001],
            'L' => [0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111],
            'M' => [0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001],
            'N' => [0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001],
            'O' => [0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110],
            'P' => [0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000],
            'Q' => [0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101],
            'R' => [0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001],
            'S' => [0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110],
            'T' => [0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100],
            'U' => [0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110],
            'V' => [0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100],
            'W' => [0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b11011, 0b10001],
            'X' => [0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001],
            'Y' => [0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100],
            'Z' => [0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111],
            '0' => [0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110],
            '1' => [0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110],
            '2' => [0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111],
            '3' => [0b11110, 0b00001, 0b00001, 0b01110, 0b00001, 0b00001, 0b11110],
            '4' => [0b10010, 0b10010, 0b10010, 0b11111, 0b00010, 0b00010, 0b00010],
            '5' => [0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110],
            '6' => [0b01110, 0b10000, 0b11110, 0b10001, 0b10001, 0b10001, 0b01110],
            '7' => [0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000],
            '8' => [0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110],
            '9' => [0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00001, 0b01110],
            '-' => [0b00000, 0b00000, 0b00000, 0b11111, 0b00000, 0b00000, 0b00000],
            '.' => [0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b01100, 0b01100],
            '_' => [0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b11111],
            ':' => [0b00000, 0b00100, 0b00100, 0b00000, 0b00100, 0b00100, 0b00000],
            _ => [0; 7],
        }
    };

    let chars: Vec<char> = text.chars().collect();
    // A character outside the built-in 5x7 font would render as a blank cell: refuse it by name
    // instead of silently dropping part of the text.
    let mut unsupported: Vec<char> = Vec::new();
    for &ch in &chars {
        if ch != ' ' && glyph(ch) == [0; 7] && !unsupported.contains(&ch) {
            unsupported.push(ch);
        }
    }
    if !unsupported.is_empty() {
        let list: Vec<String> = unsupported
            .iter()
            .map(|c| {
                if c.is_control() {
                    format!("'{}'", c.escape_default())
                } else {
                    format!("'{c}'")
                }
            })
            .collect();
        return Err(format!(
            "text3d: unsupported character(s) {} (the built-in font has A-Z, 0-9, space and - . _ : only)",
            list.join(" ")
        ));
    }
    let cell = height / 7.0;
    let pitch_x = cell * 6.0;
    let total_w = (chars.len() as f64) * pitch_x - cell;
    let x_off = -0.5 * total_w;
    let y_off = -0.5 * height;

    // Emit merged horizontal pixel runs as disjoint watertight bars with a 4% inter-row gap
    // so adjacent rows never share non-manifold edges.
    let mut out = PolyMesh::new();
    let gap = cell * 0.04;
    for (ci, &ch) in chars.iter().enumerate() {
        let rows = glyph(ch);
        let gx = x_off + (ci as f64) * pitch_x;
        for (ry, &bits) in rows.iter().enumerate() {
            let mut col = 0usize;
            while col < 5 {
                if (bits >> (4 - col)) & 1 == 0 {
                    col += 1;
                    continue;
                }
                let start = col;
                while col < 5 && ((bits >> (4 - col)) & 1) != 0 {
                    col += 1;
                }
                let run_w = ((col - start) as f64) * cell - gap;
                let bar_h = cell - gap;
                let cx = gx + ((start as f64) + 0.5 * ((col - start) as f64)) * cell;
                let cy = y_off + ((6 - ry) as f64 + 0.5) * cell;
                let mut bar = make_box(run_w, bar_h, depth, op_id);
                bar.translate(Vec3::new(cx, cy, depth * 0.5));
                out.append_mesh(&bar);
            }
        }
    }
    if out.faces.is_empty() {
        return Err("text3d produced no visible glyphs".into());
    }
    out.tag_all_faces("text");
    Ok(out)
}

/// Watertight involute-approximated metric spur gear aligned with Z, centered at origin
/// (`z in [-height/2, +height/2]`), with tooth 0 centered on the +X axis (angle 0).
///
/// Two meshing gears of the same `module` with tooth counts `z1` and `z2` placed at center
/// distance `module * (z1 + z2) / 2` (with gear 2 rotated by `180 / z2` deg for even `z2`)
/// mesh cleanly with positive clearance.
pub fn make_gear(
    teeth: usize,
    module: f64,
    height: f64,
    pressure_angle_deg: f64,
    bore: f64,
    op_id: u32,
) -> Result<PolyMesh, String> {
    if !(4..=200).contains(&teeth) {
        return Err(format!("gear: teeth must be in 4..=200 (got {teeth})"));
    }
    if !module.is_finite() || module <= 1e-6 {
        return Err(format!("gear: module must be finite and > 0 (got {module})"));
    }
    if !height.is_finite() || height <= 1e-6 {
        return Err(format!("gear: height must be finite and > 0 (got {height})"));
    }
    if !pressure_angle_deg.is_finite() || !(5.0..=45.0).contains(&pressure_angle_deg) {
        return Err(format!(
            "gear: pressure_angle must be in 5..=45 degrees (got {pressure_angle_deg})"
        ));
    }
    if !bore.is_finite() || bore < 0.0 {
        return Err(format!("gear: bore radius must be finite and >= 0 (got {bore})"));
    }

    let z = teeth as f64;
    let rp = module * z * 0.5;
    let addendum = module;
    let dedendum = 1.25 * module;
    let ra = rp + addendum;
    let rf = (rp - dedendum).max(0.1 * rp);
    let alpha = pressure_angle_deg.to_radians();
    let rb = rp * alpha.cos();

    if bore > 0.0 && bore >= rf - 1e-4 {
        return Err(format!(
            "gear: bore radius ({bore:.4}) must be smaller than root radius ({rf:.4})"
        ));
    }

    let inv_p = alpha.tan() - alpha;
    // Standard circumferential backlash per gear (~0.04 * module) ensures meshing teeth clear cleanly.
    let backlash_half_ang = (0.04 * module) / (2.0 * rp);
    let half_tooth_ang = (PI / (2.0 * z)) - backlash_half_ang;
    let half_pitch = PI / z;
    let max_half_ang = half_pitch * 0.92;
    let min_tip_ang = (half_pitch * 0.06).min(0.01);

    let inv_at_r = |r: f64| -> f64 {
        if r <= rb {
            0.0
        } else {
            let phi = (rb / r).clamp(-1.0, 1.0).acos();
            phi.tan() - phi
        }
    };
    let raw_half_ang = |r: f64| -> f64 { half_tooth_ang + inv_p - inv_at_r(r) };

    let r_start = rb.max(rf);
    // Truncate tip radius if flanks would otherwise cross (extreme low-tooth / high-pressure-angle gears).
    let r_tip = if raw_half_ang(ra) >= min_tip_ang {
        ra
    } else {
        let mut lo = r_start;
        let mut hi = ra;
        for _ in 0..24 {
            let mid = 0.5 * (lo + hi);
            if raw_half_ang(mid) >= min_tip_ang {
                lo = mid;
            } else {
                hi = mid;
            }
        }
        lo
    };

    let has_root_step = rf < rb - 1e-6 * module;
    let n_flank: usize = if teeth <= 64 { 4 } else { 3 };
    let mut flank_samples: Vec<(f64, f64)> = Vec::with_capacity(n_flank);
    for j in 0..n_flank {
        let t = (j as f64) / ((n_flank - 1) as f64);
        let r = r_start + t * (r_tip - r_start);
        let ang = raw_half_ang(r).clamp(min_tip_ang, max_half_ang);
        flank_samples.push((r, ang));
    }
    let root_ang = flank_samples[0].1;
    let tip_ang = flank_samples[n_flank - 1].1;
    // Only emit arc midpoints when arc curvature clearly exceeds self-intersection plane_eps (1e-7 * scale).
    let emit_valley_mid = (half_pitch - root_ang) > 0.015;
    let emit_tip_mid = tip_ang > 0.015;
    let pts_per_tooth = (if emit_valley_mid { 1 } else { 0 })
        + (if has_root_step { 2 } else { 0 })
        + 2 * n_flank
        + (if emit_tip_mid { 1 } else { 0 });
    let mut profile: Vec<(f64, f64)> = Vec::with_capacity(teeth * pts_per_tooth);

    for k in 0..teeth {
        let theta_c = 2.0 * PI * (k as f64) / z;
        // Valley midpoint on root circle (when wide enough to avoid near-collinear slivers)
        if emit_valley_mid {
            let (sv, cv) = (theta_c - half_pitch).sin_cos();
            profile.push((rf * cv, rf * sv));
        }

        // Lower root corner (when root circle lies below base circle)
        if has_root_step {
            let (sr, cr) = (theta_c - root_ang).sin_cos();
            profile.push((rf * cr, rf * sr));
        }

        // Lower involute flank (from r_start up to r_tip)
        for &(r, ang) in &flank_samples {
            let (s, c) = (theta_c - ang).sin_cos();
            profile.push((r * c, r * s));
        }

        // Tip midpoint (places tooth 0 tip cleanly at (r_tip, 0) on +X when arc is wide enough)
        if emit_tip_mid {
            let (st, ct) = theta_c.sin_cos();
            profile.push((r_tip * ct, r_tip * st));
        }

        // Upper involute flank (from r_tip down to r_start)
        for &(r, ang) in flank_samples.iter().rev() {
            let (s, c) = (theta_c + ang).sin_cos();
            profile.push((r * c, r * s));
        }

        // Upper root corner
        if has_root_step {
            let (sr, cr) = (theta_c + root_ang).sin_cos();
            profile.push((rf * cr, rf * sr));
        }
    }

    let hz = height * 0.5;
    if bore > 0.0 {
        let bore_segs = 32usize;
        let mut hole = Vec::with_capacity(bore_segs);
        for i in 0..bore_segs {
            let a = 2.0 * PI * (i as f64) / (bore_segs as f64);
            let (s, c) = a.sin_cos();
            hole.push((bore * c, bore * s));
        }
        crate::curves::make_extrude_2d_with_holes(&profile, &[hole], -hz, hz, op_id)
    } else {
        make_extrude_2d(&profile, -hz, hz, op_id)
    }
}

/// A turn with cos(turn / 2) below this doubles back on itself: its miter would be over a million
/// times the cross-section, too long for the self-intersection test (tolerance 1e-7 of the part's
/// size) to still resolve the cross-section.
const MIN_MITER_COS: f64 = 1e-6;

/// Adds the cross-section rings of a polyline sweep with miter joints to `m` and returns their
/// vertex indices, one ring per path point (shared by `make_tube`, `make_sweep` and
/// `curves::make_sweep_advanced`). `section(i)` is the 2D cross-section at path point `i`; `path`
/// has at least 2 points.
///
/// Each segment carries a frame, turned from the previous segment's by the minimal rotation between
/// their directions, so a straight run never twists, even on a non-planar path. The first frame is
/// built for the direction at point 0 (the first segment of an open path, `p[1] - p[n-1]` on a
/// closed one): its normal is `direction x up`, or `direction x X` within about 26 degrees of the
/// `up` axis. At a turn the ring lies on the miter plane, through the point and normal to the
/// bisector of the two segment directions: each cross-section point is placed in its segment's
/// frame and slid along the segment onto that plane. Both runs then keep their exact cross-section
/// up to the joint and meet in the same ring, which is stretched by 1 / cos(turn / 2) across the
/// bend.
///
/// Errors name what cannot be built instead of returning a folded solid: a duplicate point, a turn
/// that doubles back (it has no miter plane), and a segment too short for the miters at its ends.
pub(crate) fn add_sweep_rings(
    m: &mut PolyMesh,
    path: &[Vec3],
    closed: bool,
    up: Vec3,
    what: &str,
    section: &dyn Fn(usize) -> Vec<(f64, f64)>,
) -> Result<Vec<Vec<usize>>, String> {
    let n = path.len();
    let seg_count = if closed { n } else { n - 1 };
    let mut dirs = Vec::with_capacity(seg_count);
    for k in 0..seg_count {
        let d = (path[(k + 1) % n] - path[k]).normalized();
        if d.len_sq() < 1e-12 {
            return Err(format!("{what} path contains duplicate adjacent points"));
        }
        dirs.push(d);
    }
    // `normal` turned by the minimal rotation from direction `from` to `to` (None if parallel).
    let turn = |normal: Vec3, from: Vec3, to: Vec3| {
        let axis = from.cross(to);
        let sin_a = axis.len();
        let angle = sin_a.atan2(from.dot(to).clamp(-1.0, 1.0));
        (sin_a > 1e-9).then(|| rodrigues(normal, axis / sin_a, angle).normalized())
    };
    // The first frame is built for the direction at point 0 and turned onto the first segment. On a
    // closed path that direction is `p[1] - p[n-1]`, which keeps the profile's roll against the loop.
    let seed = if closed { (path[1] - path[n - 1]).normalized() } else { dirs[0] };
    let seed = if seed.len_sq() < 1e-12 { dirs[0] } else { seed };
    let mut normal = if seed.dot(up).abs() < 0.9 {
        seed.cross(up).normalized()
    } else {
        seed.cross(Vec3::X).normalized()
    };
    normal = turn(normal, seed, dirs[0]).unwrap_or(normal);
    let mut binormal = dirs[0].cross(normal).normalized();
    let mut frames = Vec::with_capacity(seg_count);
    frames.push((normal, binormal));
    for k in 1..seg_count {
        if let Some(turned) = turn(normal, dirs[k - 1], dirs[k]) {
            normal = turned;
            binormal = dirs[k].cross(normal).normalized();
        }
        frames.push((normal, binormal));
    }

    let mut rings: Vec<Vec<Vec3>> = Vec::with_capacity(n);
    for (i, &origin) in path.iter().enumerate() {
        // The ring comes from the segment leaving the point; an open path's last point has none.
        let k = if closed || i + 1 < n { i } else { i - 1 };
        let incoming = if closed {
            Some(dirs[(i + n - 1) % n])
        } else if i > 0 && i + 1 < n {
            Some(dirs[i - 1])
        } else {
            None
        };
        let mut miter = None;
        if let Some(d_in) = incoming {
            let bisector = d_in + dirs[k];
            if 0.5 * bisector.len() < MIN_MITER_COS {
                return Err(format!(
                    "{what}: path turns back on itself at ({}, {}, {}): a 180-degree turn has no miter joint (widen the U-turn with an extra point)",
                    origin.x, origin.y, origin.z
                ));
            }
            if d_in.cross(dirs[k]).len() > 1e-9 {
                miter = Some(bisector.normalized());
            }
        }
        let (normal, binormal, dir) = (frames[k].0, frames[k].1, dirs[k]);
        let ring = section(i).into_iter().map(|(x, y)| match miter {
            None => origin + normal * x + binormal * y,
            Some(plane) => {
                let o = normal * x + binormal * y;
                origin + o - dir * (o.dot(plane) / dir.dot(plane))
            }
        });
        rings.push(ring.collect());
    }

    // A miter that reaches past the far end of its segment makes some cross-section point run
    // backwards along the segment, folding the solid over itself between two rings. The
    // triangle-pair self-intersection test can miss such a fold, so it is refused here.
    for k in 0..seg_count {
        let (a, b) = (path[k], path[(k + 1) % n]);
        let min_run = 1e-9 * (b - a).len();
        if rings[k].iter().zip(&rings[(k + 1) % n]).any(|(p, q)| (*q - *p).dot(dirs[k]) <= min_run) {
            return Err(format!(
                "{what}: the segment from ({}, {}, {}) to ({}, {}, {}) is too short for the miter joints at its ends, so the sweep self-intersects (lengthen it, soften the turn or shrink the cross-section)",
                a.x, a.y, a.z, b.x, b.y, b.z
            ));
        }
    }
    Ok(rings.into_iter().map(|ring| ring.into_iter().map(|p| m.add_vert(p)).collect()).collect())
}

fn rodrigues(v: Vec3, axis: Vec3, angle: f64) -> Vec3 {
    let (s, c) = angle.sin_cos();
    v * c + axis.cross(v) * s + axis * (axis.dot(v) * (1.0 - c))
}
