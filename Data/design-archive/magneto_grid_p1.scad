// =====================================================================
//  MAGNETO-GRID  —  Prototype 1
//  Granular-flow / clogging apparatus for d = 3.00 mm spheres
//  Parametric OpenSCAD model.  All units millimetres.
//  Printer target: Bambu Lab A1 mini  (180 x 180 x 180 mm)
//
//  PARTS  (set "part" below, then F5 preview / F6 render / F7 export)
//    "base"     -> printed PLA channel plate            (main part, STL)
//    "lid"      -> 3 mm acrylic lid, extruded           (assembly check)
//    "lid2d"    -> lid as 2D  -> Export DXF/SVG for laser cutting
//    "stand"    -> 40 deg inclination bracket           (print 2x)
//    "assembly" -> base + lid, preview only
// =====================================================================

part = "base";

$fn = 64;

// ---------------------------------------------------------------------
// 1. PARTICLE + DIMENSIONLESS CORE   (do not change casually)
// ---------------------------------------------------------------------
d            = 3.00;      // particle diameter
H            = 3.78;      // cavity height          H/d = 1.26
W            = 10.38;     // branch / throat width  W/d = 3.46
branch_ang   = 45;        // +/- degrees from upstream centreline
branch_len   = 47.23;     // centreline length, junction origin -> exit

// ---------------------------------------------------------------------
// 2. HOPPER + THROAT
// ---------------------------------------------------------------------
hop_open        = 56.68;  // hopper opening width
hop_angle       = 55;     // hopper wall angle from horizontal  (> 45 req.)
throat_len      = 8.0;    // straight throat above the junction
hop_mouth       = 22.0;   // straight-walled reservoir above sloped walls
hopper_open_top = true;   // true -> loading mouth open at the plate edge

// ---------------------------------------------------------------------
// 3. MECHANICAL CLOG PINS  (Branch A only)
// ---------------------------------------------------------------------
pin_x     = [9.45, 23.61, 37.78];   // along Branch A centreline
pin_bore  = 3.20;                   // aperture; use ~3.0 mm pins

// ---------------------------------------------------------------------
// 4. OPTICAL THROUGH-BEAM SENSORS  (both branches)
// ---------------------------------------------------------------------
sensor_x        = 28.34;  // downstream position along branch centreline
sensor_body_d   = 3.00;   // T-1 IR emitter / receiver package diameter
sensor_bore     = 3.30;   // pocket width (measure your parts, adjust)
sensor_pocket_l = 16.0;   // pocket depth for body + shoulder
lead_slot_w     = 2.20;   // cable / lead channel out to the plate edge
aperture_wall   = 1.20;   // wall left between pocket and granular channel
aperture_w      = 1.60;   // optical window width (<< d, particles can't pass)
aperture_sill   = 1.10;   // window starts this high above the channel floor

// ---------------------------------------------------------------------
// 5. PLATE / ASSEMBLY
// ---------------------------------------------------------------------
base_t     = 6.0;    // solid floor thickness UNDER the cavity
margin     = 15.0;   // solid perimeter around the active channel
smooth_r   = 2.0;    // morphological closing radius (kills dead corners)
lid_t      = 3.0;    // acrylic thickness
m3_clear   = 3.20;   // M3 clearance hole
m3_inset   = 7.5;    // fastener inset from the plate edge
m3_pitch   = 26;     // target fastener spacing
reg_d      = 3.10;   // registration dowel hole in the PLA base (press fit)
reg_d_lid  = 3.30;   // registration hole in the acrylic lid (slip fit)
reg_depth  = 4.0;
lid_pin_holes = false;  // true -> also put pin apertures in the lid

// ---------------------------------------------------------------------
// 6. 40 DEGREE STAND  (print two)
// ---------------------------------------------------------------------
stand_ang = 40;
stand_len = 110;
stand_w   = 15;
stand_rib = 9;
stand_lip = 12;

// =====================================================================
//  DERIVED GEOMETRY  —  everything below follows from the values above
// =====================================================================
sa = sin(branch_ang);
ca = cos(branch_ang);

// Branch A axis u, outward normal n (used implicitly via rotation below):
//   u = [ sa, -ca ]      n = [ ca,  sa ]
// Both branch centrelines pass through the origin O = [0,0], which is
// the junction throat centre.  Branch length is measured from O.

// Where the vertical throat wall meets the 45 deg branch outer wall.
// Making these two walls collinear is what removes the dead corners
// that a separate "junction chamber" box would create.
y_tb   = W*(1-ca)/(2*sa);      // throat bottom  ( 2.15 mm )
y_apex = -W/(2*sa);            // anti-occlusion wedge apex ( -7.34 mm )

hop_h = (hop_open - W)/2 * tan(hop_angle);
y_h1  = y_tb + throat_len;     // start of sloped hopper walls
y_h2  = y_h1 + hop_h;          // hopper opening
y_top = y_h2 + hop_mouth;      // top of the cavity

Eo = [ branch_len*sa + W/2*ca, -branch_len*ca + W/2*sa ];  // exit, outer
Ei = [ branch_len*sa - W/2*ca, -branch_len*ca - W/2*sa ];  // exit, inner

cav_x  = max(Eo[0], hop_open/2);
cav_y0 = Ei[1];

top_margin = hopper_open_top ? 0 : margin;
pw  = 2*cav_x + 2*margin;
ph  = (y_top - cav_y0) + margin + top_margin;
py0 = cav_y0 - margin;                       // plate bottom edge

z_floor       = base_t;                      // channel floor plane
slot_floor_z  = H - sensor_body_d;           // sensor rests here...
sensor_axis_z = H - sensor_body_d/2;         // ...so the beam sits here
junc_max_w    = 2*W/ca;                      // widest point of the junction

// ---- cavity outline ------------------------------------------------
cav_pts = [
  [ hop_open/2, y_top ],
  [ hop_open/2, y_h2  ],
  [ W/2,        y_h1  ],
  [ W/2,        y_tb  ],
  Eo, Ei,
  [ 0, y_apex ],
  [ -Ei[0], Ei[1] ],
  [ -Eo[0], Eo[1] ],
  [ -W/2, y_tb ],
  [ -W/2, y_h1 ],
  [ -hop_open/2, y_h2  ],
  [ -hop_open/2, y_top ]
];

// ---- fastener + registration positions -----------------------------
nx = max(1, round((pw - 2*m3_inset)/m3_pitch));
ny = max(1, round((ph - 2*m3_inset)/m3_pitch));
xs = [ for(i=[0:nx]) -pw/2 + m3_inset + i*(pw - 2*m3_inset)/nx ];
ys = [ for(j=[0:ny]) py0   + m3_inset + j*(ph - 2*m3_inset)/ny ];

m3_pts = concat(
  [ for(x=xs) [x, ys[0]] ],                                     // bottom
  [ for(x=xs) if (!hopper_open_top || abs(x) > hop_open/2 + 5)
              [x, ys[ny]] ],                                    // top
  [ for(j=[1:ny-1]) [xs[0],  ys[j]] ],                          // left
  [ for(j=[1:ny-1]) [xs[nx], ys[j]] ],                          // right
  // extra lid clamps in solid, non-particle-contacting material
  [ [0, y_apex - 13],                                           // in the wedge
    [ 22, 15], [-22, 15],                                       // hopper flanks
    [ hop_open/2 + 8, y_top - 12], [-(hop_open/2 + 8), y_top - 12] ]
);

reg_pts = [ [-(pw/2 - 8), y_top - 45],
            [  pw/2 - 8,  y_top - 45],
            [  pw/2 - 8,  py0 + 20  ] ];   // asymmetric: no 4th hole

// =====================================================================
//  MODULES
// =====================================================================

module plate_2d() {
  translate([0, py0 + ph/2])
    offset(r = 3) square([pw - 6, ph - 6], center = true);
}

// Morphological closing: fills re-entrant corners (junction shoulders,
// hopper shoulders) and blunts the wedge tip, WITHOUT moving any
// straight wall.  H and W are therefore preserved exactly.
module cavity_2d() {
  offset(r = -smooth_r) offset(r = smooth_r) polygon(cav_pts);
}

// One sensor station on the +normal side of a branch, at local x = 0.
module sensor_cut_plus() {
  // optical window - open to the lid plane so nothing has to be bridged
  translate([-aperture_w/2, W/2 - 0.8, z_floor + aperture_sill])
    cube([aperture_w, aperture_wall + 1.6, H]);
  // component pocket (sensor drops in from above, lid retains it)
  translate([-sensor_bore/2, W/2 + aperture_wall, z_floor + slot_floor_z])
    cube([sensor_bore, sensor_pocket_l, H]);
  // lead / cable channel out to the plate edge
  translate([-lead_slot_w/2, W/2 + aperture_wall + sensor_pocket_l,
             z_floor + slot_floor_z])
    cube([lead_slot_w, 300, H]);
}

module branch_sensor_cuts() {
  rotate([0, 0, branch_ang - 90])
    translate([sensor_x, 0, 0]) {
      sensor_cut_plus();
      mirror([0, 1, 0]) sensor_cut_plus();
    }
}

module pin_cuts() {
  rotate([0, 0, branch_ang - 90])
    for (px = pin_x) {
      translate([px, 0, -1]) cylinder(d = pin_bore, h = base_t + H + 3);
      translate([px, 0, -0.01]) cylinder(d1 = pin_bore + 1.2,
                                         d2 = pin_bore, h = 0.7);
    }
}

module labels() {
  eng = 0.5;
  translate([0, 0, base_t + H - eng]) linear_extrude(eng + 0.1) {
    translate([ 30, -46]) text("A", size = 6, halign = "center",
                               valign = "center");
    translate([-30, -46]) text("B", size = 6, halign = "center",
                               valign = "center");
    rotate(branch_ang - 90)
      for (i = [0 : len(pin_x) - 1])
        translate([pin_x[i], -(W/2 + 7)])
          rotate(90 - branch_ang)
            text(str(i + 1), size = 4, halign = "center", valign = "center");
  }
}

module base() {
  difference() {
    linear_extrude(base_t + H) plate_2d();

    translate([0, 0, base_t]) linear_extrude(H + 2) cavity_2d();

    branch_sensor_cuts();
    mirror([1, 0, 0]) branch_sensor_cuts();
    pin_cuts();

    for (p = m3_pts)
      translate([p[0], p[1], -1]) cylinder(d = m3_clear, h = base_t + H + 2);

    for (p = reg_pts)
      translate([p[0], p[1], base_t + H - reg_depth])
        cylinder(d = reg_d, h = reg_depth + 1);

    labels();
  }
}

module lid_2d() {
  difference() {
    plate_2d();
    for (p = m3_pts)  translate(p) circle(d = m3_clear + 0.2);
    for (p = reg_pts) translate(p) circle(d = reg_d_lid);
    if (lid_pin_holes)
      rotate(branch_ang - 90)
        for (px = pin_x) translate([px, 0]) circle(d = pin_bore + 0.2);
  }
}

module stand() {
  h = stand_len * tan(stand_ang);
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
//  DIMENSION REPORT  (appears in the OpenSCAD console)
// =====================================================================
echo(str("H/d               = ", H/d));
echo(str("W/d               = ", W/d));
echo(str("wedge apex y      = ", y_apex, " mm below throat"));
echo(str("junction max width= ", junc_max_w, " mm  (", junc_max_w/d, " d)"));
echo(str("hopper height     = ", hop_h, " mm"));
echo(str("plate             = ", pw, " x ", ph, " x ", base_t + H, " mm"));
echo(str("A1 mini 180x180   = ", (pw < 178 && ph < 178) ? "FITS" : "TOO BIG"));
echo(str("beam axis height  = ", sensor_axis_z,
         " mm above floor  (mid-cavity = ", H/2, ")"));
echo(str("stand height      = ", stand_len*tan(stand_ang), " mm"));

// =====================================================================
//  PART SELECTION
// =====================================================================
if      (part == "base")  base();
else if (part == "lid")   translate([0,0,base_t+H]) linear_extrude(lid_t) lid_2d();
else if (part == "lid2d") lid_2d();
else if (part == "stand") stand();
else if (part == "assembly") {
  base();
  color("LightSkyBlue", 0.35)
    translate([0,0,base_t+H]) linear_extrude(lid_t) lid_2d();
}
