//! Opt-in CPU companion for bounded sculpt and texture preparation.
//! Provides budget validation, immutable-source height displacement, UV diagnostics,
//! UV-space object-normal previews and ORM packing. Not a full ray/cage baker.
use std::fmt;

mod topology;
pub use topology::{inspect_topology, taubin_smooth, TaubinSettings, TopologyReport};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct SculptBudget {
    pub max_vertices: usize, pub max_triangles: usize, pub max_texture_pixels: usize,
    pub max_resident_bytes: usize, pub chunk_vertices: usize,
}
impl Default for SculptBudget {
    fn default() -> Self { Self { max_vertices: 2_000_000, max_triangles: 4_000_000,
        max_texture_pixels: 16_777_216, max_resident_bytes: 1_500_000_000, chunk_vertices: 65_536 } }
}
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum SculptError {
    EmptyMesh, InvalidIndex { triangle: usize, index: u32 }, InvalidUvCount,
    InvalidHeightMap, InvalidDimensions, BudgetExceeded(&'static str),
    NonFiniteInput(&'static str), InvalidChannelLength(&'static str),
}
impl fmt::Display for SculptError { fn fmt(&self,f:&mut fmt::Formatter<'_>)->fmt::Result { write!(f,"{self:?}") } }
impl std::error::Error for SculptError {}

#[derive(Debug, Clone, PartialEq)]
pub struct SculptMesh {
    pub positions: Vec<[f32;3]>, pub triangles: Vec<[u32;3]>,
    /// One UV per vertex; UV seams require split vertices, as in glTF.
    pub uvs: Vec<[f32;2]>,
}
impl SculptMesh {
    fn storage_bytes(&self) -> Result<usize, SculptError> {
        self.positions.len().checked_mul(20).and_then(|v| self.triangles.len().checked_mul(12).and_then(|t| v.checked_add(t)))
            .ok_or(SculptError::BudgetExceeded("mesh byte size overflow"))
    }
    pub fn validate(&self,b:SculptBudget)->Result<(),SculptError>{
        if self.positions.is_empty()||self.triangles.is_empty(){return Err(SculptError::EmptyMesh);}
        if self.positions.len()>b.max_vertices{return Err(SculptError::BudgetExceeded("vertex count"));}
        if self.triangles.len()>b.max_triangles{return Err(SculptError::BudgetExceeded("triangle count"));}
        if self.uvs.len()!=self.positions.len(){return Err(SculptError::InvalidUvCount);}
        if self.positions.iter().flatten().any(|v|!v.is_finite()){return Err(SculptError::NonFiniteInput("positions"));}
        if self.uvs.iter().flatten().any(|v|!v.is_finite()){return Err(SculptError::NonFiniteInput("UVs"));}
        for (ti,t) in self.triangles.iter().enumerate(){for &ix in t{if ix as usize>=self.positions.len(){return Err(SculptError::InvalidIndex{triangle:ti,index:ix});}}}
        let bytes=self.storage_bytes()?;
        if bytes>b.max_resident_bytes{return Err(SculptError::BudgetExceeded("mesh resident bytes"));}
        Ok(())
    }
}
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
pub struct HeightMapView<'a>{pub width:usize,pub height:usize,pub samples:&'a[u16]}
impl HeightMapView<'_>{
    fn sample(&self,u:f32,v:f32)->f32{
        let x=u.clamp(0.,1.)*(self.width-1) as f32;let y=v.clamp(0.,1.)*(self.height-1) as f32;
        let x0=x.floor() as usize;let y0=y.floor() as usize;let x1=(x0+1).min(self.width-1);let y1=(y0+1).min(self.height-1);
        let tx=x-x0 as f32;let ty=y-y0 as f32;
        let a=self.samples[y0*self.width+x0] as f32/65535.;let b=self.samples[y0*self.width+x1] as f32/65535.;
        let c=self.samples[y1*self.width+x0] as f32/65535.;let d=self.samples[y1*self.width+x1] as f32/65535.;
        (a*(1.-tx)+b*tx)*(1.-ty)+(c*(1.-tx)+d*tx)*ty
    }
}
fn norm(v:[f32;3])->[f32;3]{let l=(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]).sqrt();if l>1e-20{[v[0]/l,v[1]/l,v[2]/l]}else{[0.,0.,1.]}}
fn sub(a:[f32;3],b:[f32;3])->[f32;3]{[a[0]-b[0],a[1]-b[1],a[2]-b[2]]}
fn cross(a:[f32;3],b:[f32;3])->[f32;3]{[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]}
fn add(a:[f32;3],b:[f32;3])->[f32;3]{[a[0]+b[0],a[1]+b[1],a[2]+b[2]]}
pub fn vertex_normals(m:&SculptMesh)->Result<Vec<[f32;3]>,SculptError>{
    if m.positions.is_empty(){return Err(SculptError::EmptyMesh);}
    for (ti,t) in m.triangles.iter().enumerate(){for &ix in t{if ix as usize>=m.positions.len(){return Err(SculptError::InvalidIndex{triangle:ti,index:ix});}}}
    let mut ns=vec![[0.;3];m.positions.len()];
    for t in &m.triangles{let a=m.positions[t[0] as usize];let b=m.positions[t[1] as usize];let c=m.positions[t[2] as usize];let n=cross(sub(b,a),sub(c,a));for &ix in t{let i=ix as usize;ns[i]=add(ns[i],n);}}
    Ok(ns.into_iter().map(norm).collect())
}
/// Displace an independent mesh copy along area-weighted vertex normals using a 16-bit height image.
pub fn displace_height(src:&SculptMesh,map:HeightMapView<'_>,scale:f32,midlevel:f32,b:SculptBudget)->Result<SculptMesh,SculptError>{
    src.validate(b)?;
    let peak=src.storage_bytes()?.checked_mul(2).and_then(|v|src.positions.len().checked_mul(12).and_then(|n|v.checked_add(n)))
        .ok_or(SculptError::BudgetExceeded("displacement memory estimate overflow"))?;
    if peak>b.max_resident_bytes{return Err(SculptError::BudgetExceeded("displacement peak resident bytes"));}
    if map.width<2||map.height<2||map.width.checked_mul(map.height)!=Some(map.samples.len()){return Err(SculptError::InvalidHeightMap);}
    if !scale.is_finite()||!midlevel.is_finite(){return Err(SculptError::NonFiniteInput("displacement settings"));}
    if map.width.checked_mul(map.height).ok_or(SculptError::BudgetExceeded("height map overflow"))?>b.max_texture_pixels{return Err(SculptError::BudgetExceeded("height map pixels"));}
    let ns=vertex_normals(src)?;let mut out=src.clone();let chunk=b.chunk_vertices.max(1);
    for start in (0..out.positions.len()).step_by(chunk){for i in start..(start+chunk).min(out.positions.len()){
        let d=(map.sample(src.uvs[i][0],src.uvs[i][1])-midlevel)*scale;
        for axis in 0..3{out.positions[i][axis]+=ns[i][axis]*d;}
    }}Ok(out)
}
#[derive(Debug,Clone,Copy,Default,PartialEq,Eq)]
pub struct UvDiagnostics{pub triangles_checked:usize,pub degenerate_uv_triangles:usize,pub out_of_bounds_vertices:usize}
pub fn inspect_uvs(m:&SculptMesh)->Result<UvDiagnostics,SculptError>{
    if m.uvs.len()!=m.positions.len(){return Err(SculptError::InvalidUvCount);}
    if m.uvs.iter().flatten().any(|v|!v.is_finite()){return Err(SculptError::NonFiniteInput("UVs"));}
    for (ti,t) in m.triangles.iter().enumerate(){for &ix in t{if ix as usize>=m.positions.len(){return Err(SculptError::InvalidIndex{triangle:ti,index:ix});}}}
    let out=m.uvs.iter().filter(|p|p[0]<0.||p[0]>1.||p[1]<0.||p[1]>1.).count();let mut deg=0;
    for t in &m.triangles{let a=m.uvs[t[0] as usize];let b=m.uvs[t[1] as usize];let c=m.uvs[t[2] as usize];
        let area=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if area.abs()<=1e-12{deg+=1;}}
    Ok(UvDiagnostics{triangles_checked:m.triangles.len(),degenerate_uv_triangles:deg,out_of_bounds_vertices:out})
}
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
pub struct BakeSettings{pub width:usize,pub height:usize}
#[derive(Debug,Clone,PartialEq,Eq)]
pub struct RgbaImage{pub width:usize,pub height:usize,pub pixels:Vec<u8>}
impl RgbaImage{
    fn alloc(w:usize,h:usize,b:SculptBudget)->Result<Self,SculptError>{
        let n=w.checked_mul(h).ok_or(SculptError::BudgetExceeded("image pixel overflow"))?;
        if w==0||h==0{return Err(SculptError::InvalidDimensions);}
        if n>b.max_texture_pixels{return Err(SculptError::BudgetExceeded("image pixels"));}
        if n.checked_mul(4).ok_or(SculptError::BudgetExceeded("image byte overflow"))?>b.max_resident_bytes{return Err(SculptError::BudgetExceeded("image resident bytes"));}
        Ok(Self{width:w,height:h,pixels:vec![0;n*4]})
    }
}
/// Rasterize interpolated object-space vertex normals into UV space. This is a preview,
/// not a tangent-space high-to-low projection bake; uncovered texels remain transparent.
pub fn bake_object_normal_preview(m:&SculptMesh,s:BakeSettings,b:SculptBudget)->Result<RgbaImage,SculptError>{
    m.validate(b)?;
    let pixels=s.width.checked_mul(s.height).ok_or(SculptError::BudgetExceeded("normal preview pixel overflow"))?;
    let peak=m.storage_bytes()?.checked_add(m.positions.len().checked_mul(12).ok_or(SculptError::BudgetExceeded("normal buffer overflow"))?)
        .and_then(|v|pixels.checked_mul(4).and_then(|n|v.checked_add(n))).ok_or(SculptError::BudgetExceeded("normal preview memory estimate overflow"))?;
    if peak>b.max_resident_bytes{return Err(SculptError::BudgetExceeded("normal preview peak resident bytes"));}
    if s.width<2||s.height<2{return Err(SculptError::InvalidDimensions);}let mut img=RgbaImage::alloc(s.width,s.height,b)?;let ns=vertex_normals(m)?;let w=s.width as f32;let h=s.height as f32;
    for t in &m.triangles{let ids=[t[0] as usize,t[1] as usize,t[2] as usize];let uv=[m.uvs[ids[0]],m.uvs[ids[1]],m.uvs[ids[2]]];
        let area=(uv[1][0]-uv[0][0])*(uv[2][1]-uv[0][1])-(uv[1][1]-uv[0][1])*(uv[2][0]-uv[0][0]);if area.abs()<1e-12{continue;}
        let minx=(uv.iter().map(|p|p[0]).fold(f32::INFINITY,f32::min).clamp(0.,1.)*(w-1.)).floor() as usize;
        let maxx=(uv.iter().map(|p|p[0]).fold(f32::NEG_INFINITY,f32::max).clamp(0.,1.)*(w-1.)).ceil() as usize;
        let miny=(uv.iter().map(|p|p[1]).fold(f32::INFINITY,f32::min).clamp(0.,1.)*(h-1.)).floor() as usize;
        let maxy=(uv.iter().map(|p|p[1]).fold(f32::NEG_INFINITY,f32::max).clamp(0.,1.)*(h-1.)).ceil() as usize;
        for y in miny..=maxy{for x in minx..=maxx{let p=[x as f32/(w-1.),y as f32/(h-1.)];
            let b1=((p[0]-uv[0][0])*(uv[2][1]-uv[0][1])-(p[1]-uv[0][1])*(uv[2][0]-uv[0][0]))/area;
            let b2=((uv[1][0]-uv[0][0])*(p[1]-uv[0][1])-(uv[1][1]-uv[0][1])*(p[0]-uv[0][0]))/area;let b0=1.-b1-b2;
            if b0>=-1e-5&&b1>=-1e-5&&b2>=-1e-5{let n=norm([ns[ids[0]][0]*b0+ns[ids[1]][0]*b1+ns[ids[2]][0]*b2,
                ns[ids[0]][1]*b0+ns[ids[1]][1]*b1+ns[ids[2]][1]*b2,ns[ids[0]][2]*b0+ns[ids[1]][2]*b1+ns[ids[2]][2]*b2]);
                let i=(y*s.width+x)*4;img.pixels[i]=((n[0]*0.5+0.5)*255.).round() as u8;img.pixels[i+1]=((n[1]*0.5+0.5)*255.).round() as u8;
                img.pixels[i+2]=((n[2]*0.5+0.5)*255.).round() as u8;img.pixels[i+3]=255;}}}
    }Ok(img)
}

#[derive(Debug,Clone,Copy,PartialEq)]
pub struct ProjectionSettings {
    pub width:usize,
    pub height:usize,
    pub max_ray_distance:f32,
    pub ray_epsilon:f32,
    /// Hard upper bound on brute-force ray/triangle tests. A BVH backend is a later optimization.
    pub max_triangle_tests:usize,
}
fn dot(a:[f32;3],b:[f32;3])->f32{a[0]*b[0]+a[1]*b[1]+a[2]*b[2]}
fn scale3(v:[f32;3],s:f32)->[f32;3]{[v[0]*s,v[1]*s,v[2]*s]}
fn ray_triangle(o:[f32;3],d:[f32;3],a:[f32;3],b:[f32;3],c:[f32;3])->Option<(f32,f32,f32)>{
    let e1=sub(b,a);let e2=sub(c,a);let h=cross(d,e2);let det=dot(e1,h);
    if det.abs()<1e-8{return None;}let inv=1.0/det;let s=sub(o,a);let u=inv*dot(s,h);
    if !(0.0..=1.0).contains(&u){return None;}let q=cross(s,e1);let v=inv*dot(d,q);
    if v<0.0||u+v>1.0{return None;}let t=inv*dot(e2,q);
    if t>=0.0{Some((t,u,v))}else{None}
}
/// Bake a tangent-space normal map by projecting low-mesh UV texels onto a high mesh.
/// This deterministic CPU reference uses brute-force ray/triangle tests, so the configured
/// test budget is mandatory. It does not perform UV padding/dilation and is intended for
/// small/medium validation fixtures until a BVH accelerator is implemented.
pub fn bake_tangent_normal_map(
    high:&SculptMesh,low:&SculptMesh,settings:ProjectionSettings,b:SculptBudget
)->Result<RgbaImage,SculptError>{
    high.validate(b)?;low.validate(b)?;
    if settings.width<2||settings.height<2||!settings.max_ray_distance.is_finite()
        ||!settings.ray_epsilon.is_finite()||settings.max_ray_distance<=0.0||settings.ray_epsilon<0.0{
        return Err(SculptError::InvalidDimensions);
    }
    let pixels=settings.width.checked_mul(settings.height).ok_or(SculptError::BudgetExceeded("projection pixel overflow"))?;
    let tests=pixels.checked_mul(high.triangles.len()).and_then(|n|n.checked_mul(2))
        .ok_or(SculptError::BudgetExceeded("projection test count overflow"))?;
    if tests>settings.max_triangle_tests{return Err(SculptError::BudgetExceeded("projection ray/triangle tests"));}
    let high_normals=vertex_normals(high)?;let low_normals=vertex_normals(low)?;
    let memory=high.storage_bytes()?.checked_add(low.storage_bytes()?)
        .and_then(|n|high_normals.len().checked_mul(12).and_then(|x|n.checked_add(x)))
        .and_then(|n|low_normals.len().checked_mul(12).and_then(|x|n.checked_add(x)))
        .and_then(|n|pixels.checked_mul(4).and_then(|x|n.checked_add(x)))
        .ok_or(SculptError::BudgetExceeded("projection memory estimate overflow"))?;
    if memory>b.max_resident_bytes{return Err(SculptError::BudgetExceeded("projection peak resident bytes"));}
    let mut image=RgbaImage::alloc(settings.width,settings.height,b)?;
    let w=settings.width as f32;let h=settings.height as f32;
    for tri in &low.triangles{
        let ids=[tri[0] as usize,tri[1] as usize,tri[2] as usize];
        let uv=[low.uvs[ids[0]],low.uvs[ids[1]],low.uvs[ids[2]]];
        let area=(uv[1][0]-uv[0][0])*(uv[2][1]-uv[0][1])-(uv[1][1]-uv[0][1])*(uv[2][0]-uv[0][0]);
        if area.abs()<1e-12{continue;}
        let p0=low.positions[ids[0]];let p1=low.positions[ids[1]];let p2=low.positions[ids[2]];
        let e1=sub(p1,p0);let e2=sub(p2,p0);
        let du1=[uv[1][0]-uv[0][0],uv[1][1]-uv[0][1]];
        let du2=[uv[2][0]-uv[0][0],uv[2][1]-uv[0][1]];
        let det=du1[0]*du2[1]-du1[1]*du2[0];
        if det.abs()<1e-12{continue;}
        let inv=1.0/det;
        let raw_t=scale3(sub(scale3(e1,du2[1]),scale3(e2,du1[1])),inv);
        let raw_b=scale3(sub(scale3(e2,du1[0]),scale3(e1,du2[0])),inv);
        let minx=(uv.iter().map(|p|p[0]).fold(f32::INFINITY,f32::min).clamp(0.0,1.0)*(w-1.0)).floor() as usize;
        let maxx=(uv.iter().map(|p|p[0]).fold(f32::NEG_INFINITY,f32::max).clamp(0.0,1.0)*(w-1.0)).ceil() as usize;
        let miny=(uv.iter().map(|p|p[1]).fold(f32::INFINITY,f32::min).clamp(0.0,1.0)*(h-1.0)).floor() as usize;
        let maxy=(uv.iter().map(|p|p[1]).fold(f32::NEG_INFINITY,f32::max).clamp(0.0,1.0)*(h-1.0)).ceil() as usize;
        for y in miny..=maxy{for x in minx..=maxx{
            let q=[x as f32/(w-1.0),y as f32/(h-1.0)];
            let b1=((q[0]-uv[0][0])*(uv[2][1]-uv[0][1])-(q[1]-uv[0][1])*(uv[2][0]-uv[0][0]))/area;
            let b2=((uv[1][0]-uv[0][0])*(q[1]-uv[0][1])-(uv[1][1]-uv[0][1])*(q[0]-uv[0][0]))/area;
            let b0=1.0-b1-b2;if b0< -1e-5||b1< -1e-5||b2< -1e-5{continue;}
            let point=add(add(scale3(p0,b0),scale3(p1,b1)),scale3(p2,b2));
            let ln=norm(add(add(scale3(low_normals[ids[0]],b0),scale3(low_normals[ids[1]],b1)),scale3(low_normals[ids[2]],b2)));
            let tangent0=sub(raw_t,scale3(ln,dot(raw_t,ln)));let tangent=norm(tangent0);
            let handed=if dot(cross(ln,tangent),raw_b)<0.0{-1.0}else{1.0};
            let bitangent=scale3(norm(cross(ln,tangent)),handed);
            let mut best: Option<(f32,[f32;3])> = None;
            for sign in [1.0f32,-1.0f32]{
                let origin=add(point,scale3(ln,settings.ray_epsilon*sign));
                let direction=scale3(ln,-sign);
                for ht in &high.triangles{
                    let hi=[ht[0] as usize,ht[1] as usize,ht[2] as usize];
                    if let Some((distance,u,v))=ray_triangle(origin,direction,high.positions[hi[0]],high.positions[hi[1]],high.positions[hi[2]]){
                        if distance<=settings.max_ray_distance&&best.is_none_or(|(d,_)|distance<d){
                            let a=1.0-u-v;
                            let hn=norm(add(add(scale3(high_normals[hi[0]],a),scale3(high_normals[hi[1]],u)),scale3(high_normals[hi[2]],v)));
                            best=Some((distance,hn));
                        }
                    }
                }
            }
            if let Some((_,hn))=best{
                let mut mapped=[dot(hn,tangent),dot(hn,bitangent),dot(hn,ln)];
                if mapped[2]<0.0{mapped=scale3(mapped,-1.0);}
                let mapped=norm(mapped);let i=(y*settings.width+x)*4;
                image.pixels[i]=((mapped[0]*0.5+0.5)*255.0).round() as u8;
                image.pixels[i+1]=((mapped[1]*0.5+0.5)*255.0).round() as u8;
                image.pixels[i+2]=((mapped[2]*0.5+0.5)*255.0).round() as u8;image.pixels[i+3]=255;
            }
        }}
    }
    Ok(image)
}


#[derive(Debug,Clone,Copy,PartialEq)]
pub struct AoSettings{
    pub width:usize,pub height:usize,pub samples:usize,pub radius:f32,pub ray_epsilon:f32,
    /// Hard upper bound on brute-force AO ray/triangle tests.
    pub max_triangle_tests:usize,
}
#[derive(Debug,Clone,PartialEq,Eq)]
pub struct GrayImage{pub width:usize,pub height:usize,pub pixels:Vec<u8>}
fn radical_inverse(mut bits:u32)->f32{
    bits=bits.rotate_right(16);bits=((bits&0x5555_5555)<<1)|((bits&0xAAAA_AAAA)>>1);
    bits=((bits&0x3333_3333)<<2)|((bits&0xCCCC_CCCC)>>2);
    bits=((bits&0x0F0F_0F0F)<<4)|((bits&0xF0F0_F0F0)>>4);
    bits=((bits&0x00FF_00FF)<<8)|((bits&0xFF00_FF00)>>8);
    bits as f32*2.3283064365386963e-10
}
/// Generate a deterministic cosine-weighted ambient-occlusion map from high-mesh ray hits.
/// This reference path is brute-force and requires a strict triangle-test budget.
pub fn bake_ambient_occlusion(high:&SculptMesh,low:&SculptMesh,settings:AoSettings,b:SculptBudget)->Result<GrayImage,SculptError>{
    high.validate(b)?;low.validate(b)?;
    if settings.width<2||settings.height<2||settings.samples==0||!settings.radius.is_finite()
        ||!settings.ray_epsilon.is_finite()||settings.radius<=0.0||settings.ray_epsilon<0.0{
        return Err(SculptError::InvalidDimensions);
    }
    let pixels=settings.width.checked_mul(settings.height).ok_or(SculptError::BudgetExceeded("AO pixel overflow"))?;
    let tests=pixels.checked_mul(settings.samples).and_then(|n|n.checked_mul(high.triangles.len()))
        .ok_or(SculptError::BudgetExceeded("AO test count overflow"))?;
    if tests>settings.max_triangle_tests{return Err(SculptError::BudgetExceeded("AO ray/triangle tests"));}
    let high_normals=vertex_normals(high)?;let low_normals=vertex_normals(low)?;
    let memory=high.storage_bytes()?.checked_add(low.storage_bytes()?)
        .and_then(|n|high_normals.len().checked_mul(12).and_then(|x|n.checked_add(x)))
        .and_then(|n|low_normals.len().checked_mul(12).and_then(|x|n.checked_add(x)))
        .and_then(|n|pixels.checked_add(n)).ok_or(SculptError::BudgetExceeded("AO memory estimate overflow"))?;
    if memory>b.max_resident_bytes{return Err(SculptError::BudgetExceeded("AO peak resident bytes"));}
    let mut image=GrayImage{width:settings.width,height:settings.height,pixels:vec![255;pixels]};
    let w=settings.width as f32;let h=settings.height as f32;
    for tri in &low.triangles{
        let ids=[tri[0] as usize,tri[1] as usize,tri[2] as usize];let uv=[low.uvs[ids[0]],low.uvs[ids[1]],low.uvs[ids[2]]];
        let area=(uv[1][0]-uv[0][0])*(uv[2][1]-uv[0][1])-(uv[1][1]-uv[0][1])*(uv[2][0]-uv[0][0]);
        if area.abs()<1e-12{continue;}
        let p0=low.positions[ids[0]];let p1=low.positions[ids[1]];let p2=low.positions[ids[2]];
        let e1=sub(p1,p0);let e2=sub(p2,p0);let du1=[uv[1][0]-uv[0][0],uv[1][1]-uv[0][1]];
        let du2=[uv[2][0]-uv[0][0],uv[2][1]-uv[0][1]];let det=du1[0]*du2[1]-du1[1]*du2[0];
        if det.abs()<1e-12{continue;}let inv=1.0/det;
        let raw_t=scale3(sub(scale3(e1,du2[1]),scale3(e2,du1[1])),inv);
        let raw_b=scale3(sub(scale3(e2,du1[0]),scale3(e1,du2[0])),inv);
        let minx=(uv.iter().map(|p|p[0]).fold(f32::INFINITY,f32::min).clamp(0.0,1.0)*(w-1.0)).floor() as usize;
        let maxx=(uv.iter().map(|p|p[0]).fold(f32::NEG_INFINITY,f32::max).clamp(0.0,1.0)*(w-1.0)).ceil() as usize;
        let miny=(uv.iter().map(|p|p[1]).fold(f32::INFINITY,f32::min).clamp(0.0,1.0)*(h-1.0)).floor() as usize;
        let maxy=(uv.iter().map(|p|p[1]).fold(f32::NEG_INFINITY,f32::max).clamp(0.0,1.0)*(h-1.0)).ceil() as usize;
        for y in miny..=maxy{for x in minx..=maxx{
            let q=[x as f32/(w-1.0),y as f32/(h-1.0)];
            let b1=((q[0]-uv[0][0])*(uv[2][1]-uv[0][1])-(q[1]-uv[0][1])*(uv[2][0]-uv[0][0]))/area;
            let b2=((uv[1][0]-uv[0][0])*(q[1]-uv[0][1])-(uv[1][1]-uv[0][1])*(q[0]-uv[0][0]))/area;
            let b0=1.0-b1-b2;if b0< -1e-5||b1< -1e-5||b2< -1e-5{continue;}
            let point=add(add(scale3(p0,b0),scale3(p1,b1)),scale3(p2,b2));
            let n=norm(add(add(scale3(low_normals[ids[0]],b0),scale3(low_normals[ids[1]],b1)),scale3(low_normals[ids[2]],b2)));
            let tangent=norm(sub(raw_t,scale3(n,dot(raw_t,n))));
            let handed=if dot(cross(n,tangent),raw_b)<0.0{-1.0}else{1.0};
            let bitangent=scale3(norm(cross(n,tangent)),handed);let origin=add(point,scale3(n,settings.ray_epsilon));
            let mut hits=0usize;
            for sample in 0..settings.samples{
                let u=(sample as f32+0.5)/settings.samples as f32;let v=radical_inverse(sample as u32);
                let radius=u.sqrt();let phi=std::f32::consts::TAU*v;let z=(1.0-u).sqrt();
                let dir=norm(add(add(scale3(tangent,radius*phi.cos()),scale3(bitangent,radius*phi.sin())),scale3(n,z)));
                let mut blocked=false;
                for ht in &high.triangles{
                    let hi=[ht[0] as usize,ht[1] as usize,ht[2] as usize];
                    if let Some((distance,_,_))=ray_triangle(origin,dir,high.positions[hi[0]],high.positions[hi[1]],high.positions[hi[2]]){
                        if distance<=settings.radius{blocked=true;break;}
                    }
                }
                if blocked{hits+=1;}
            }
            image.pixels[y*settings.width+x]=(((settings.samples-hits) as f32/settings.samples as f32)*255.0).round() as u8;
        }}
    }
    Ok(image)
}

/// Pack linear grayscale channels in glTF ORM order: R=AO, G=roughness, B=metallic.
pub fn pack_orm(w:usize,h:usize,ao:&[u8],rough:&[u8],metal:&[u8],b:SculptBudget)->Result<RgbaImage,SculptError>{
    let n=w.checked_mul(h).ok_or(SculptError::BudgetExceeded("ORM pixel overflow"))?;
    if n==0{return Err(SculptError::InvalidDimensions);}
    if ao.len()!=n{return Err(SculptError::InvalidChannelLength("AO"));}
    if rough.len()!=n{return Err(SculptError::InvalidChannelLength("roughness"));}
    if metal.len()!=n{return Err(SculptError::InvalidChannelLength("metallic"));}
    let mut img=RgbaImage::alloc(w,h,b)?;for i in 0..n{let j=i*4;img.pixels[j]=ao[i];img.pixels[j+1]=rough[i];img.pixels[j+2]=metal[i];img.pixels[j+3]=255;}Ok(img)
}
#[cfg(test)]mod tests{
 use super::*;fn quad()->SculptMesh{SculptMesh{positions:vec![[0.,0.,0.],[1.,0.,0.],[1.,1.,0.],[0.,1.,0.]],triangles:vec![[0,1,2],[0,2,3]],uvs:vec![[0.,0.],[1.,0.],[1.,1.],[0.,1.]]}}
 #[test]fn displacement_is_non_destructive(){let m=quad();let before=m.clone();let h=[65535u16;4];let o=displace_height(&m,HeightMapView{width:2,height:2,samples:&h},1.,0.,SculptBudget::default()).unwrap();assert_eq!(m,before);assert!(o.positions.iter().all(|p|(p[2]-1.).abs()<1e-5));}
 #[test]fn uv_diagnostics_detect_degenerate(){let mut m=quad();m.uvs[2]=m.uvs[1];assert_eq!(inspect_uvs(&m).unwrap().degenerate_uv_triangles,1);}
 #[test]fn normal_preview_rasterizes(){let i=bake_object_normal_preview(&quad(),BakeSettings{width:16,height:16},SculptBudget::default()).unwrap();assert_eq!(i.pixels.len(),1024);assert!(i.pixels.iter().any(|v|*v>0));}
 #[test]fn tangent_projection_bakes_flat_normal(){let m=quad();let img=bake_tangent_normal_map(&m,&m,ProjectionSettings{width:8,height:8,max_ray_distance:0.1,ray_epsilon:0.0001,max_triangle_tests:10000},SculptBudget::default()).unwrap();assert!(img.pixels.chunks_exact(4).any(|p|p[3]==255&&p[2]>240));}
 #[test]fn orm_channel_order(){let i=pack_orm(1,1,&[10],&[20],&[30],SculptBudget::default()).unwrap();assert_eq!(&i.pixels[..4],&[10,20,30,255]);}
 #[test]fn ambient_occlusion_flat_plane_is_open(){let m=quad();let img=bake_ambient_occlusion(&m,&m,AoSettings{width:8,height:8,samples:4,radius:1.0,ray_epsilon:0.001,max_triangle_tests:10000},SculptBudget::default()).unwrap();assert!(img.pixels.iter().any(|v|*v==255));}
 #[test]fn ambient_occlusion_rejects_excessive_work(){let m=quad();let r=bake_ambient_occlusion(&m,&m,AoSettings{width:8,height:8,samples:16,radius:1.0,ray_epsilon:0.001,max_triangle_tests:1},SculptBudget::default());assert!(matches!(r,Err(SculptError::BudgetExceeded("AO ray/triangle tests"))));}
 #[test]fn projection_rejects_excessive_work(){let m=quad();let r=bake_tangent_normal_map(&m,&m,ProjectionSettings{width:32,height:32,max_ray_distance:1.0,ray_epsilon:0.001,max_triangle_tests:10},SculptBudget::default());assert!(matches!(r,Err(SculptError::BudgetExceeded("projection ray/triangle tests"))));}
 #[test]fn vertex_normals_reject_invalid_indices(){let mut m=quad();m.triangles[0][0]=99;assert!(matches!(vertex_normals(&m),Err(SculptError::InvalidIndex{..})));}
 #[test]fn budget_rejects_large_mesh(){let mut b=SculptBudget::default();b.max_vertices=3;assert!(matches!(quad().validate(b),Err(SculptError::BudgetExceeded("vertex count"))));}
}
