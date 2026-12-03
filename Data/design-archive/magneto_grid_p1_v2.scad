// =====================================================================
//  MAGNETO-GRID  —  Prototype 1  (revision 2)
//  Granular-flow / cascade-clogging apparatus, d = 3.00 mm spheres
//  Parametric OpenSCAD model.  All units millimetres.
//  Printer target: Bambu Lab A1 mini  (180 x 180 x 180 mm)
//
//  CHANGES vs rev 1
//   - NO holes anywhere in the channel floor.  The floor is continuous.
//     (A 3.20 mm floor aperture would have swallowed 3.00 mm balls.)
//   - Both branches now DISCHARGE THROUGH THE PLATE EDGE.  The two lower
//     corners are cut on the branch exit planes, so each corridor ends
//     flush with the boundary and balls fall free into a cup.
//   - Clogging is IMPOSED, not hoped for: three gate stations are slots
//     in the acrylic lid.  A blade of nose width p drops in and narrows
//     the corridor locally to W_eff = W - p.  Six blades give
//     W_eff/d = 3.0 / 2.5 / 2.0 / 1.5 / 1.0 / 0.
//   - Sensor leads now exit DOWNWARD through the base, not through long
//     slots in the top face.
//
//  PARTS  (set "part", then F5 preview / F6 render / F7 export)
//    "base"     -> printed PLA channel plate                (STL)
//    "lid"      -> 3 mm acrylic lid, extruded          (assembly check)
//    "lid2d"    -> lid as 2D  -> Export DXF/SVG for laser cutting
//    "gates"    -> the six clog blades, laid out for printing (STL)
//    "stand"    -> 40 deg inclination bracket          (print 2x)
//    "assembly" -> base + lid + one blade, preview only
// =====================================================================

part = "base";

$fn = 64;

// ---------------------------------------------------------------------
// 1. PARTICLE + DIMENSIONLESS CORE   (do not change casually)
// ---------------------------------------------------------------------
d          = 3.00;      // particle diameter
H          = 3.78;      // cavity height          H/d = 1.26
W          = 10.38;     // branch / throat width  W/d = 3.46
branch_ang = 45;        // +/- degrees from upstream centreline
branch_len = 47.23;     // centreline length, junction origin -> exit

// ---------------------------------------------------------------------
// 2. HOPPER + THROAT
// ---------------------------------------------------------------------
hop_open        = 56.68;
hop_angle       = 55;     // wall angle from horizontal (> 45 required)
throat_len      = 8.0;
hop_mouth       = 22.0;   // straight reservoir above the sloped walls
hopper_open_top = true;   // loading mouth open at the plate edge

// ---------------------------------------------------------------------
// 3. CLOG GATE STATIONS  (Branch A only) — slots in the LID
// ---------------------------------------------------------------------
gate_x     = [9.45, 23.61, 37.78];   // along Branch A centreline
gate_t     = 2.00;                   // blade thickness
gate_clear = 0.30;                   // slot clearance on the thickness
// Blade set, expressed as the aperture ratio it leaves behind:
gate_ratio = [3.0, 2.5, 2.0, 1.5, 1.0, 0.0];   // W_eff / d

// ---------------------------------------------------------------------
// 4. OPTICAL THROUGH-BEAM SENSORS  (both branches)
// ---------------------------------------------------------------------
sensor_x        = 28.34;  // downstream position along branch centreline
sensor_body_d   = 3.00;   // T-1 IR emitter / receiver package diameter
sensor_bore     = 3.30;   // pocket width — measure your parts, adjust
sensor_pocket_l = 12.0;
lead_bore       = 2.60;   // vertical wire exit through the base
aperture_wall   = 1.20;   // wall between pocket and granular channel
aperture_w      = 1.60;   // optical window width (<< d)
aperture_sill   = 1.10;   // window starts this high above the floor

// ---------------------------------------------------------------------
// 5. PLATE / ASSEMBLY
// ---------------------------------------------------------------------
base_t    = 6.0;     // solid floor thickness UNDER the cavity
margin    = 15.0;    // solid perimeter around the active channel
smooth_r  = 2.0;     // morphological closing radius (kills dead corners)
lid_t     = 3.0;     // acrylic thickness
m3_clear  = 3.20;
m3_inset  = 7.5;
m3_pitch  = 26;
reg_d     = 3.10;    // dowel hole in the PLA base (press fit)
reg_d_lid = 3.30;    // same hole in the acrylic lid (slip fit)
reg_depth = 4.0;

// ---------------------------------------------------------------------
// 6. 40 DEGREE STAND  (print two)
// ---------------------------------------------------------------------
stand_ang = 40;
stand_len = 110;
stand_w   = 15;
stand_rib = 9;
stand_lip = 12;

// =====================================================================
//  DERIVED GEOMETRY
// =====================================================================
sa = sin(branch_ang);
ca = cos(branch_ang);

// Branch A axis u = [sa,-ca], outward normal n = [ca,sa].
// Both branch centrelines pass through the origin = the junction throat
// centre, and branch_len is measured from there.

y_tb   = W*(1-ca)/(2*sa);   // throat bottom: vertical wall meets 45 deg wall
y_apex = -W/(2*sa);         // anti-occlusion wedge apex

hop_h = (hop_open - W)/2 * tan(hop_angle);
y_h1  = y_tb + throat_len;
y_h2  = y_h1 + hop_h;
y_top = y_h2 + hop_mouth;

Eo = [ branch_len*sa + W/2*ca, -branch_len*ca + W/2*sa ];  // exit, outer
Ei = [ branch_len*sa - W/2*ca, -branch_len*ca - W/2*sa ];  // exit, inner

xR = max(Eo[0], hop_open/2) + margin;      // plate half width
yB = Ei[1] - margin;                       // plate bottom edge
yC = (xR*sa - branch_len)/ca;              // where the exit plane meets x=xR
xC = (branch_len + yB*ca)/sa;              // ...and where it meets y=yB
pw = 2*xR;
ph = y_top - yB;

z_floor       = base_t;
slot_floor_z  = H - sensor_body_d;
sensor_axis_z = H - sensor_body_d/2;
junc_max_w    = 2*W/ca;
gate_slot_w   = gate_t + gate_clear;
lead_y        = W/2 + aperture_wall + sensor_pocket_l - 1.6;

// ---- cavity outline ------------------------------------------------
cav_pts = [
  [ hop_open/2, y_top ], [ hop_open/2, y_h2 ], [ W/2, y_h1 ], [ W/2, y_tb ],
  Eo, Ei, [0, y_apex], [-Ei[0], Ei[1]], [-Eo[0], Eo[1]],
  [ -W/2, y_tb ], [ -W/2, y_h1 ], [ -hop_open/2, y_h2 ], [ -hop_open/2, y_top ]
];

// ---- plate outline: rectangle with both lower corners cut on the
//      branch exit planes, so the corridors discharge off the edge ----
plate_pts = [ [ xR, y_top], [ xR, yC], [ xC, yB],
              [-xC, yB   ], [-xR, yC], [-xR, y_top] ];

// ---- fasteners -----------------------------------------------------
function edge_holes(p1, p2, nrm) =
  let (L = norm(p2 - p1), n = max(1, round(L/m3_pitch)), dir = (p2 - p1)/L)
  [ for (i = [0:n-1]) p1 + dir*((i + 0.5)*L/n) + nrm*m3_inset ];

m3_pts = concat(
  [ for (p = edge_holes([-xR,y_top], [xR,y_top], [0,-1]))
        if (!hopper_open_top || abs(p[0]) > hop_open/2 + 5) p ],   // top
  edge_holes([ xR,y_top], [ xR,yC ], [-1, 0]),                     // right
  edge_holes([ xR,yC   ], [ xC,yB ], [-sa, ca]),                   // chamfer A
  edge_holes([ xC,yB   ], [-xC,yB ], [ 0, 1]),                     // bottom
  edge_holes([-xC,yB   ], [-xR,yC ], [ sa, ca]),                   // chamfer B
  edge_holes([-xR,yC   ], [-xR,y_top], [1, 0]),                    // left
  // extra lid clamps, all in solid non-particle-contacting material
  [ [0, y_apex - 13], [22, 15], [-22, 15], [34, 50], [-34, 50] ]
);

reg_pts = [ [-(xR - 8), 14], [xR - 8, 14], [-(xR - 8), -12] ];  // asymmetric

// =====================================================================
//  MODULES
// =====================================================================

module plate_2d() { polygon(plate_pts); }

// Morphological closing fills every re-entrant corner (junction and
// hopper shoulders) and blunts the wedge tip without moving any
// straight wall, so H and W are preserved exactly.
module cavity_2d() {
  offset(r = -smooth_r) offset(r = smooth_r) polygon(cav_pts);
}

// One sensor station on the +normal side of a branch, at local x = 0.
module sensor_cut_plus() {
  // optical window, open to the lid plane so nothing has to be bridged
  translate([-aperture_w/2, W/2 - 0.8, z_floor + aperture_sill])
    cube([aperture_w, aperture_wall + 1.6, H]);
  // component pocket: sensor drops in from above, the lid retains it
  translate([-sensor_bore/2, W/2 + aperture_wall, z_floor + slot_floor_z])
    cube([sensor_bore, sensor_pocket_l, H]);
  // wires leave downward through the base
  translate([0, lead_y, -1]) cylinder(d = lead_bore, h = z_floor + H);
}

module branch_sensor_cuts() {
  rotate([0, 0, branch_ang - 90])
    translate([sensor_x, 0, 0]) {
      sensor_cut_plus();
      mirror([0, 1, 0]) sensor_cut_plus();
    }
}

module labels() {
  eng = 0.5;
  translate([0, 0, base_t + H - eng]) linear_extrude(eng + 0.1) {
    translate([ 40, -5]) text("A", size = 6, halign = "center", valign = "center");
    translate([-40, -5]) text("B", size = 6, halign = "center", valign = "center");
    rotate(branch_ang - 90)
      for (i = [0 : len(gate_x) - 1])
        translate([gate_x[i], -(W/2 + 13)])
          rotate(90 - branch_ang)
            text(str("G", i + 1), size = 3.5, halign = "center", valign = "center");
  }
}

module base() {
  difference() {
    linear_extrude(base_t + H) plate_2d();
    translate([0, 0, base_t]) linear_extrude(H + 2) cavity_2d();
    branch_sensor_cuts();
    mirror([1, 0, 0]) branch_sensor_cuts();
    for (p = m3_pts)
      translate([p[0], p[1], -1]) cylinder(d = m3_clear, h = base_t + H + 2);
    for (p = reg_pts)
      translate([p[0], p[1], base_t + H - reg_depth])
        cylinder(d = reg_d, h = reg_depth + 1);
    labels();
  }
}

// Gate slot: exactly W long so its ends coincide with the channel walls.
// Seat a blade against either end and W_eff = W - p, deterministically.
module gate_slots_2d() {
  rotate(branch_ang - 90)
    for (gx = gate_x)
      translate([gx, 0]) square([gate_slot_w, W], center = true);
}

module lid_2d() {
  difference() {
    plate_2d();
    for (p = m3_pts)  translate(p) circle(d = m3_clear + 0.2);
    for (p = reg_pts) translate(p) circle(d = reg_d_lid);
    gate_slots_2d();
  }
}

// ---- clog blades ----------------------------------------------------
// nose width p -> leaves an aperture of W - p against the far wall
module blade(p) {
  nose_h = lid_t + H - 0.15;
  fl_t   = 2.5;
  fl_x   = p + 14;
  fl_y   = 14;
  union() {
    linear_extrude(fl_t)
      translate([fl_x/2 - 2, 0]) offset(r = 2) square([fl_x - 4, fl_y - 4], center = true);
    // nose flush with the x = 0 edge of the flange: that edge is the datum
    translate([0, -gate_t/2, fl_t]) cube([p, gate_t, nose_h]);
    // ratio label, embossed
    translate([p + 4, 0, fl_t]) linear_extrude(0.6)
      text(str(round((W - p)/d*10)/10), size = 4.5, halign = "left", valign = "center");
  }
}

module gates() {
  pitch = 20;
  for (i = [0 : len(gate_ratio) - 1])
    translate([0, i*pitch, 0]) blade(W - gate_ratio[i]*d);
}

module stand() {
  h = stand_len*tan(stand_ang);
  linear_extrude(stand_w)
    union() {
      difference() {
        polygon([[0,0], [stand_len,0], [0,h]]);
        offset(r = -stand_rib) polygon([[0,0], [stand_len,0], [0,h]]);
      }
      translate([stand_len, 0]) rotate(180 - stand_ang)
        translate([0, -stand_lip]) square([8, stand_lip]);
    }
}

// =====================================================================
//  DIMENSION REPORT
// =====================================================================
echo(str("H/d                  = ", H/d));
echo(str("W/d                  = ", W/d));
echo(str("junction max width   = ", junc_max_w, " mm = ", junc_max_w/d, " d"));
echo(str("wedge apex           = ", y_apex, " mm below throat"));
echo(str("plate                = ", pw, " x ", ph, " x ", base_t + H, " mm"));
echo(str("A1 mini 180x180      = ", (pw < 178 && ph < 178) ? "FITS" : "TOO BIG"));
echo(str("beam axis            = ", sensor_axis_z, " mm above floor (mid = ", H/2, ")"));
echo(str("gate slot            = ", gate_slot_w, " x ", W, " mm, in the LID"));
echo(str("blade nose widths    = ", [for(k = gate_ratio) W - k*d]));
echo(str("stand height         = ", stand_len*tan(stand_ang), " mm"));

// =====================================================================
//  PART SELECTION
// =====================================================================
if      (part == "base")  base();
else if (part == "lid")   translate([0,0,base_t+H]) linear_extrude(lid_t) lid_2d();
else if (part == "lid2d") lid_2d();
else if (part == "gates") gates();
else if (part == "stand") stand();
else if (part == "assembly") {
  base();
  color("LightSkyBlue", 0.35)
    translate([0,0,base_t+H]) linear_extrude(lid_t) lid_2d();
  // one blade seated at gate 3, leaving W_eff/d = 1.5
  color("Tomato")
    rotate([0,0,branch_ang-90])
      translate([gate_x[2], -W/2, base_t+H+lid_t])
        rotate([0,0,-90]) rotate([0,180,0])
          translate([0,0,-(lid_t+H-0.15)-2.5]) blade(W - 1.5*d);
}
