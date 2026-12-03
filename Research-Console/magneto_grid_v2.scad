// MAGNETO-GRID v2 -- 12-corridor chassis, 3 mm spheres, floor electromagnets.
// Millimetres. OpenSCAD 2021.01 compatible. Source topology: proposal Fig. 7.
// A1 mini: main base 160 x 174 x 9.8 mm; feeder prints separately.
// Print fit_coupon FIRST. Acrylic lids are CUT parts, not opaque printed lids.
// Empty core sockets admit balls: install flush cores or dummy plugs before use.
// Coil performance and spontaneous clogging require physical validation.

/* [Part selection] */
part = "base"; // [base,core_guide,core_guides,assembly,gate_preview,receiver_preview,mounts_preview,drive_cheek,support_cheek,motor_mount_plate,feeder,gate,gate_guide_cap,servo_gate_bracket,return_inlet_cap,outlet_receiver,outlet_receiver_lid,outlet_mount_bridge,splice,dummy_plug,fit_coupon,collection_cup,alignment_pins,main_lid2d,feeder_lid2d,main_lid,feeder_lid,layout2d]

/* [Ball path -- nominal finished dimensions] */
ball_d = 3.00;
W = 10.40;
H = 3.80;
edge_L = 40;               // Increased from preliminary 25 to clear real LED packages.
base_t = 6;
junction_r = 0.6;          // Rounds splitter noses locally, preserves straight W.
lid_t = 3;                 // Clear acrylic, underside sits at base_t + H.
plate_w = 160;
plate_h = 174;
plate_top = 34;

/* [Magnetic floor patch] */
core_side = 3.00;          // Assumes 3 x 3 mm actual core cross-section.
core_clear = 0.30;         // TOTAL across square; 3.30 socket matches tested coupon fit.
dummy_fit_clear = 0.10;    // TOTAL clearance: 3.20 mm printed plug for 3.30 mm base socket.
patch_from_end = 14;       // From downstream NODE CENTRE; ~7 mm before node flare.
guide_core_side = 3.00;    // Measured square steel core side; edit for guide reprints only.
guide_core_clear = 0.30;  // TOTAL guide-hole clearance (3.30 mm opening at defaults).
guide_t = 12;             // Axial support length below the already-printed base.
guide_mount_pitch = 11;    // Two blind mounting pilots beneath floor, +/-5.5.
guide_pilot = 2.60;        // M3 hand-tapped/self-threaded; do not over-tighten.
guide_pilot_depth = 3.5;   // Leaves 2.5 mm intact floor above mounting pilots.

/* [IR -- one facing pair on every edge] */
sensor_from_start = 18;    // From upstream node centre; 8 mm before core centre.
led_body_d = 3.00;
led_body_clear = 0.25;
led_body_len = 4.50;       // Dome tip to start of flange; measure actual parts.
led_flange_d = 4.00;       // User's measured larger base/flange.
led_flange_clear = 0.20;   // 4.20 mm flange pocket matches tested coupon fit.
led_flange_len = 1.20;
led_pin_pitch = 2.54;
lead_hole_d = 1.30;        // TWO independent exits per LED: 48 total.
tail_len = 2.50;
beam_z = 1.50;            // Height above floor, through sphere centres.
aperture_wall = 1.20;
aperture_w = 1.20;        // Less than bead diameter; no bead escape into pocket.
aperture_h = 1.20;

/* [Feeder] */
feed_w = 40;
feed_L = 152;
feed_end_wall = 4;
feed_gate_y = 10;
feed_cover_split = 24;     // Printed guide cap + separate acrylic service cover.
feed_return_split = 124;   // Loading cover ends; removable tube-inlet cap begins.
feed_return_w = 18;       // Widened receiver pocket, tapering to 10.4 mm queue.
return_tube_id = 16;      // ASSUMED bore for measured 20 mm OD; measure tube wall.
return_tube_od = 20;      // User-confirmed outside diameter; connector is replaceable.
return_socket_clear = 0.30;
return_socket_h = 12;
return_clamp_pilot = 2.60; // FOUR radial M3 tap pilots per socket; never pierce tube.
return_socket_wall = 4;   // Outer diameter 28 mm for the nominal 20 mm tube.
receiver_w = 40;
receiver_L = 38;
receiver_h = 18;
receiver_lid_t = 3;
servo_mount_x = 15;       // Four through-holes for upright servo bracket feet.
servo_mount_y = [32,44];
servo_plate_y = 24.5;     // Ear mounting plane; adjust horn/pin alignment physically.
servo_body_l = 23;        // TowerPro nominal body; ear/shaft dimensions provisional.
servo_body_w = 12.2;
servo_ear_pitch = 27.5;   // Measure actual clone; M2 slots allow vertical adjustment.
servo_shaft_offset = 6.1; // Shaft centre from short end along 23 mm body.
servo_window_clear = .8;
crank_r = 5;             // M2 pin in SUPPLIED horn, 5 mm from shaft centre.
gate_angle_limit = 30;   // Relative to horizontal: -30 closed, +30 open.
gate_preview_angle = -30;
gate_pin_d = 2.0;
gate_slot_clear = .50;
gate_head_z = 20;        // Slot centre in CLOSED blade, above feeder underside.
gate_guide_top = 16.1;
gate_t = 2.00;
gate_clear = 0.35;
gate_embed = 1.50;         // Blade guides extend this far into each sidewall.
gate_floor_recess = 0.30;
splice_t = 3;

/* [Camera and tilt mounting provisions] */
camera_mount_x = 48;       // Two M3 slots per side for a future camera bridge.
camera_mount_y = [5,19];
camera_slot_w = 3.40;
camera_slot_len = 8;       // Overall end-to-end length.
tilt_mount_x = 73;         // M4 through slots in unchannelled outer margins.
tilt_mount_y = [-35,-88];
tilt_slot_w = 4.40;
tilt_slot_len = 10;
tilt_axis_y = -61.5;       // Provisional axis; balance complete rig before motor use.
tilt_axis_drop = 30;       // Axis 30 mm behind underside, parallel to board x axis.
tilt_shaft_d = 5.00;       // Measure reused motor/stub shaft; not an Ender lead screw.
tilt_shaft_clear = 0.20;   // Clearance hole; does NOT clamp or act as a bearing.
tilt_hub_pitch = 24;       // Four M3 holes for a future hub/bearing adapter.
motor_hole_pitch = 31;    // Nominal NEMA17 face pattern; verify salvaged motor.
motor_pilot_d = 22.40;    // Clearance for nominal 22 mm locating boss.
motor_mount_slot_w = 3.40;
motor_mount_slot_len = 5.40;

/* [Detail] */
labels = true;
show_lids = false;         // Assembly preview only; true displays clear covers.
$fn = 40;
eps = 0.02;

// y increases UPHILL. z=0 underside, z=6 ball floor, z=9.8 cover underside.
a = edge_L/sqrt(2);
nodes = [[0,0],[-a,-a],[a,-a],[-2*a,-2*a],[0,-2*a],[2*a,-2*a],
         [-a,-3*a],[a,-3*a],[0,-4*a]];
// Index + 1 is corridor number in proposal, not arbitrary drawing order.
edges = [[0,2],[1,4],[3,6],[2,5],[4,7],[6,8],
         [0,1],[1,3],[2,4],[4,6],[5,7],[7,8]];
plate_bottom = plate_top-plate_h;
top_z = base_t+H;
patch_s = edge_L-patch_from_end;
core_socket = core_side+core_clear;
guide_core_socket = guide_core_side+guide_core_clear;
body_bore = led_body_d+led_body_clear;
flange_bore = led_flange_d+led_flange_clear;
sensor_front = W/2+aperture_wall;
flange_start = sensor_front+led_body_len;
tail_start = flange_start+led_flange_len;
pin_y = tail_start+tail_len-0.8;
gate_w = W+2*gate_embed;
gate_slot_t = gate_t+gate_clear;
main_lid_holes = concat(
    [for (x=[-72,72]) for(y=[24,-23,-70,-116]) [x,y]],
    [[-26,24],[26,24],[-26,plate_bottom+8],[26,plate_bottom+8]],
    [[0,-a],[-a,-2*a],[a,-2*a],[0,-3*a]]);
gate_cap_holes = [for(x=[-15,15]) for(y=[4,18]) [x,y]];
feeder_lid_holes = concat(gate_cap_holes,
    [for(x=[-15,15]) for(y=[62,118]) [x,y]]);
return_cap_holes = [for(x=[-16,16]) for(y=[128,148]) [x,y]];
receiver_lid_holes = [for(x=[-15,15]) for(y=[-33,-5]) [x,y]];
gate_closed_z = base_t-gate_floor_recess;
gate_stroke = 2*crank_r*sin(gate_angle_limit);
servo_axis_z = gate_head_z+crank_r*sin(gate_angle_limit);
servo_body_cx = servo_body_l/2-servo_shaft_offset;

assert(core_side>0 && core_socket< W);
assert(guide_core_side>0 && guide_core_socket>guide_core_side,
       "Guide core side and clearance must be positive");
assert(guide_core_side<core_socket,
       "Measured core is too wide for the already-printed base socket");
assert(dummy_fit_clear>0 && dummy_fit_clear<core_socket-2.5,
       "Dummy plug must have a positive, small clearance in the printed socket");
assert(lead_hole_d < led_pin_pitch-0.8, "Need at least 0.8 mm solid web between lead holes");
assert(guide_pilot_depth<=base_t-2, "Mounting pilots must not reach ball floor");
assert(patch_s-sensor_from_start>5, "Insufficient separation of sensor and floor patch");
assert(plate_w<=174 && plate_h<=174, "Allow brim on 180 mm A1 mini bed");
assert(return_tube_id>ball_d+2 && return_tube_od>return_tube_id,
       "Return tube needs ball clearance and wall thickness");
assert(return_tube_od+2*return_socket_wall<=feed_L-feed_return_split,
       "Tube socket outgrows feeder cap: resize cap first");
assert(gate_stroke>H+gate_floor_recess+.3,"Gate does not fully clear channel");
assert(nodes[3][0]-W/2>-plate_w/2+10 && nodes[8][1]>plate_bottom+15,
       "Changed edge_L no longer fits plate: resize/recheck geometry");

function ep(i) = nodes[edges[i][0]];
function eq(i) = nodes[edges[i][1]];
function eu(i) = (eq(i)-ep(i))/edge_L;
function en(i) = [-eu(i)[1],eu(i)[0]];
function angle(i) = atan2(eu(i)[1],eu(i)[0]);
function at(i,s) = ep(i)+s*eu(i);

module edge_at(i,s) {
    p=at(i,s);
    translate([p[0],p[1],0]) rotate([0,0,angle(i)]) children();
}
module rr2(w,h,r=2) { offset(r=r) square([w-2*r,h-2*r],center=true); }
module main_outline() {
    translate([0,(plate_top+plate_bottom)/2]) rr2(plate_w,plate_h,3);
}
module capsule(p,q,w) { hull() {translate(p)circle(d=w);translate(q)circle(d=w);} }
module path_raw() {
    for(e=edges) capsule(nodes[e[0]],nodes[e[1]],W);
    translate([-W/2,0]) square([W,plate_top+2]);
    translate([-W/2,plate_bottom-2]) square([W,nodes[8][1]-plate_bottom+2]);
}
module path_2d() { offset(r=-junction_r) offset(r=junction_r) path_raw(); }

// Vertical screw hole (also used in cut templates).
module hole_at(p,d,z,h) {translate([p[0],p[1],z])cylinder(d=d,h=h);}
module cylinder_y(d,len) { rotate([-90,0,0]) cylinder(d=d,h=len); }

module mount_slot_2d(w,len) {
    assert(len>=w);
    hull()for(s=[-1,1])translate([0,s*(len-w)/2])circle(d=w);
}
module mounting_cuts_2d() {
    for(s=[-1,1])for(y=camera_mount_y)
        translate([s*camera_mount_x,y])mount_slot_2d(camera_slot_w,camera_slot_len);
    for(s=[-1,1])for(y=tilt_mount_y)
        translate([s*tilt_mount_x,y])mount_slot_2d(tilt_slot_w,tilt_slot_len);
}
module mounting_lid_windows() {
    // Feet/washers bear directly on printed plastic, not on the acrylic.
    for(s=[-1,1])translate([s*camera_mount_x,12])square([12,28],center=true);
    for(s=[-1,1])for(y=tilt_mount_y)
        translate([s*(tilt_mount_x+1),y])square([14,16],center=true);
}

// Side cheeks print flat on their outside face. The flange grows upward.
// Axes need external bearings and retained hubs/stub shafts in the later stand.
module tilt_cheek(drive=false) {
    difference() {
        union(){
            translate([-35,0,0])cube([70,60,6]);
            translate([-35,0,0])cube([70,6,22]);
            // Two gussets under the mounting flange, outside hub screw pattern.
            for(u=[-35,31])translate([u,0,0])rotate([90,0,90])
                linear_extrude(4)polygon([[6,6],[6,20],[20,6]]);
        }
        translate([0,tilt_axis_drop,-eps])cylinder(d=drive?motor_pilot_d:tilt_shaft_d+tilt_shaft_clear,h=6+2*eps);
        hp=drive?motor_hole_pitch:tilt_hub_pitch;
        for(u=[-hp/2,hp/2])for(v=[-hp/2,hp/2])
            translate([u,tilt_axis_drop+v,-eps])linear_extrude(6+2*eps)
                mount_slot_2d(3.4,drive?motor_mount_slot_len:3.4);
        // Round flange holes match centres of the adjustable slots in the base.
        for(y=tilt_mount_y)translate([tilt_axis_y-y,-eps,13])cylinder_y(4.4,6+2*eps);
        // Access clearance for existing cover fastener at (+/-72,-70).
        translate([tilt_axis_y+70,-eps,14])cylinder_y(8,6+2*eps);
    }
}
module cheeks_installed() {
    // local u -> -global y, v -> -global z, w -> +global x
    for(s=[-1,1])scale([-s,1,1])
        multmatrix([[0,0,1,-86],[-1,0,0,tilt_axis_y],[0,-1,0,0],[0,0,0,1]])tilt_cheek(s==-1);
}
module motor_mount_plate() {
    // STATIONARY motor bracket face: attach outer M4 slots to future stand.
    // This plate is not screwed rigidly to the rotating cheek.
    difference(){
        linear_extrude(5)rr2(64,48,3);
        translate([0,0,-eps])cylinder(d=motor_pilot_d,h=5+2*eps);
        for(x=[-motor_hole_pitch/2,motor_hole_pitch/2])for(y=[-motor_hole_pitch/2,motor_hole_pitch/2])
            translate([x,y,-eps])linear_extrude(5+2*eps)mount_slot_2d(motor_mount_slot_w,motor_mount_slot_len);
        for(x=[-28,28])for(y=[-12,12])translate([x,y,-eps])
            linear_extrude(5+2*eps)mount_slot_2d(4.4,8);
    }
}

// Drop-in horizontal LED trough: round body support + wider flange relief.
// Body and flange centres share exactly the same optical axis.
module open_trough(d,y0,len) {
    translate([0,y0,base_t+beam_z]) cylinder_y(d,len);
    translate([-d/2,y0,base_t+beam_z])cube([d,len,H+2]);
}
module sensor_plus_cut(flange_d=flange_bore) {
    // Baffled square optical tunnel, roof remains solid under acrylic.
    translate([-aperture_w/2,W/2-eps,base_t+beam_z-aperture_h/2])
        cube([aperture_w,aperture_wall+2*eps,aperture_h]);
    open_trough(body_bore,sensor_front,led_body_len+eps);
    open_trough(flange_d,flange_start,led_flange_len+eps);
    // Separate lead-bend grooves: solid divider remains between both pins.
    for(x=[-led_pin_pitch/2,led_pin_pitch/2]) {
        translate([x-lead_hole_d/2,tail_start,base_t+beam_z-0.65])
            cube([lead_hole_d,tail_len,H+2]);
        hole_at([x,pin_y],lead_hole_d,-eps,top_z+2*eps);
    }
}
module sensor_pair_cut() {
    sensor_plus_cut(); mirror([0,1,0])sensor_plus_cut();
}
module core_cut(sz=core_socket, depth=top_z) {
    translate([-sz/2,-sz/2,-eps])cube([sz,sz,depth+2*eps]);
}
module core_mount_pilots() {
    for(x=[-guide_mount_pitch/2,guide_mount_pitch/2])
        hole_at([x,0],guide_pilot,-eps,guide_pilot_depth+eps);
}
module dock_screw_pilots(is_main=true) {
    for(x=[-14,14])hole_at([x,is_main?plate_top-10:10],2.6,-eps,4+eps);
}
module dock_pin_cuts(is_main=true) {
    for(x=[-10,10])
        translate([x,is_main?plate_top-5.5:-eps,3])cylinder_y(3.2,5.5+eps);
}
module main_markings() {
    for(i=[0:11]) edge_at(i,patch_s+2)
        translate([0,W/2+4,top_z-.35])linear_extrude(.4)
            rotate(-angle(i))text(str(i+1),size=2.5,halign="center",valign="center");
    translate([-60,plate_top-7,top_z-.35])linear_extrude(.4)
        text("MAGNETO GRID",size=3,halign="left");
}
module base() {
    difference() {
        linear_extrude(top_z)main_outline();
        translate([0,0,base_t])linear_extrude(H+eps)path_2d();
        for(i=[0:11]) {
            edge_at(i,sensor_from_start)sensor_pair_cut();
            edge_at(i,patch_s){core_cut();core_mount_pilots();}
        }
        for(p=main_lid_holes)hole_at(p,3.3,-eps,top_z+2*eps);
        translate([0,0,-eps])linear_extrude(top_z+2*eps)mounting_cuts_2d();
        dock_screw_pilots(true); dock_pin_cuts(true);
        if(labels)main_markings();
    }
}
module main_lid_2d() {
    difference(){main_outline();for(p=main_lid_holes)translate(p)circle(d=3.5);mounting_lid_windows();}
}

// Separate feeder. Its high end is filled by a replaceable return-tube cap.
// The old top-loading cover remains removable for inspection and servicing.
module feed_outline() {translate([0,feed_L/2])rr2(feed_w,feed_L,2);}
module feeder() {
    difference() {
        linear_extrude(top_z)feed_outline();
        translate([-W/2,-eps,base_t])cube([W,feed_L-feed_end_wall+eps,H+eps]);
        // A gradual transition avoids a sharp constriction below the return port.
        translate([0,0,base_t])linear_extrude(H+eps)
            polygon([[-W/2,112],[W/2,112],[feed_return_w/2,feed_return_split],
                     [feed_return_w/2,feed_L-feed_end_wall],
                     [-feed_return_w/2,feed_L-feed_end_wall],
                     [-feed_return_w/2,feed_return_split]]);
        translate([-gate_w/2,feed_gate_y-gate_slot_t/2,base_t-gate_floor_recess])
            cube([gate_w,gate_slot_t,H+gate_floor_recess+eps]);
        for(p=feeder_lid_holes)hole_at(p,3.3,-eps,top_z+2*eps);
        for(p=return_cap_holes)hole_at(p,3.3,-eps,top_z+2*eps);
        for(x=[-servo_mount_x,servo_mount_x])for(y=servo_mount_y)
            hole_at([x,y],3.3,-eps,top_z+2*eps);
        dock_screw_pilots(false); dock_pin_cuts(false);
        if(labels)for(y=[40,70,100,130])translate([10,y,top_z-.35])
            linear_extrude(.4)text(str(y-feed_gate_y),size=2.5);
    }
}
module feeder_lid_2d() {
    difference() {
        intersection(){feed_outline();translate([-feed_w/2-1,-eps])
            square([feed_w+2,feed_return_split+eps]);}
        for(p=feeder_lid_holes)translate(p)circle(d=3.5);
        // Only the upstream service cover is acrylic. The printed gate cap
        // supplies positive blade guides and covers the downstream 24 mm.
        translate([-feed_w/2-1,-1])square([feed_w+2,feed_cover_split+1.2]);
        // Servo feet bear on printed feeder, through open-sided lid notches.
        for(s=[-1,1])translate([s*15-5.3,24.2])square([10.6,30]);
    }
}
module gate_flat() {
    // Scotch-yoke blade. Stock horn + loose M2 pin drive BOTH directions.
    // Flat print: local y becomes installed z. Slot allows sideways pin travel.
    slot_z=gate_head_z-gate_closed_z;
    linear_extrude(gate_t)difference(){
        union(){
            translate([-gate_w/2+.10,0])square([gate_w-.20,slot_z+eps]);
            translate([0,slot_z])rr2(22,7,1);
        }
        capsule([crank_r*cos(gate_angle_limit)-1.3,slot_z],
                [crank_r+1.3,slot_z],gate_pin_d+gate_slot_clear);
    }
}
module gate_guide_cap() {
    difference(){
        union(){
            translate([-feed_w/2,0,0])cube([feed_w,feed_cover_split,lid_t]);
            translate([-10,feed_gate_y-3,0])cube([20,6,gate_guide_top-top_z]);
        }
        translate([-gate_w/2-.15,feed_gate_y-gate_slot_t/2,-eps])
            cube([gate_w+.3,gate_slot_t,gate_guide_top-top_z+2*eps]);
        for(p=gate_cap_holes)hole_at(p,3.5,-eps,lid_t+2*eps);
    }
}
// Both sockets have FOUR radial M3 tap pilots, plus the four flange holes.
// z=0 is flange bottom; tube seats at z=lid_t, not against an arbitrary screw.
module tube_socket() {
    difference(){
        cylinder(d=return_tube_od+2*return_socket_wall,h=return_socket_h);
        translate([0,0,-eps])cylinder(d=return_tube_od+return_socket_clear,h=return_socket_h+2*eps);
        for(a=[0,90,180,270])rotate([0,0,a])
            translate([return_tube_od/2-1,0,return_socket_h/2])rotate([0,90,0])
                cylinder(d=return_clamp_pilot,h=return_socket_wall+3);
    }
}
// Separate feeder roof; its socket can be resized/reprinted after tube measurement.
// z=0 underside, installed on the feeder's z=top_z top face.
module return_inlet_cap() {
    difference() {
        union(){
            translate([-feed_w/2,feed_return_split,0])
                cube([feed_w,feed_L-feed_return_split,lid_t]);
            translate([0,138,lid_t])
                tube_socket();
        }
        translate([0,138,-eps])cylinder(d=return_tube_id,h=lid_t+eps);
        for(p=return_cap_holes)hole_at(p,3.5,-eps,lid_t+2*eps);
    }
}
// Installed coordinates: shaft parallel to y, horn faces downstream.
// Body passes through frame; ears fasten with M2 screws, washers and nuts.
module servo_bracket_installed() {
    difference(){
        union(){
            translate([-22,servo_plate_y,top_z])cube([50,4,26]);
            for(s=[-1,1])translate([s*15-5,servo_plate_y,top_z])cube([10,26,4]);
            // Gussets stand outside the servo-body window.
            for(x=[-19,18])translate([x,servo_plate_y,top_z])
                rotate([90,0,90])linear_extrude(3)polygon([[4,4],[4,16],[17,4]]);
        }
        translate([servo_body_cx-(servo_body_l+servo_window_clear)/2,servo_plate_y-eps,
                   servo_axis_z-(servo_body_w+1.6)/2])
            cube([servo_body_l+servo_window_clear,4+2*eps,servo_body_w+1.6]);
        for(x=[servo_body_cx-servo_ear_pitch/2,servo_body_cx+servo_ear_pitch/2])
            translate([x,servo_plate_y-eps,servo_axis_z])rotate([-90,0,0])
                linear_extrude(4+2*eps)mount_slot_2d(2.4,5);
        for(x=[-servo_mount_x,servo_mount_x])for(y=servo_mount_y)
            translate([x,y,top_z-eps])linear_extrude(4+2*eps)mount_slot_2d(3.5,8);
    }
}
// Print upright frame front-face DOWN; feet and gussets then grow vertically.
module servo_gate_bracket() {
    translate([0,0,-servo_plate_y])rotate([90,0,0])servo_bracket_installed();
}
// 40 x 38 x 18 mm closed-top shell, funnelled to a BOTTOM tube opening.
// Separate bridge reuses the already-printed base's x=+/-26, y=-132 holes.
module receiver_installed() {
    difference(){
        translate([-receiver_w/2,-receiver_L,0])cube([receiver_w,receiver_L,receiver_h]);
        translate([0,-receiver_L/2,-eps]){
            cylinder(d1=return_tube_id,d2=30,h=10+eps);
            translate([0,0,10])cylinder(d=30,h=receiver_h-13+eps);
        }
        translate([-W/2-.2,-12,base_t-.2])cube([W+.4,12+eps,H+.4]);
        for(p=receiver_lid_holes)hole_at(p,2.6,-eps,8+eps);
    }
}
// Export roof-down: open underside faces up, no large roof bridge in printing.
module outlet_receiver() {translate([0,0,receiver_h])rotate([180,0,0])receiver_installed();}
// Export socket UP; flip 180 degrees about y to install underneath receiver.
module outlet_receiver_lid() {
    difference(){
        union(){
            translate([-receiver_w/2,-receiver_L,0])cube([receiver_w,receiver_L,receiver_lid_t]);
            translate([0,-receiver_L/2,receiver_lid_t])tube_socket();
        }
        translate([0,-receiver_L/2,-eps])cylinder(d=return_tube_id,h=receiver_lid_t+2*eps);
        for(p=receiver_lid_holes)hole_at(p,3.3,-eps,receiver_lid_t+2*eps);
    }
}
module receiver_lid_installed() {mirror([0,0,1])outlet_receiver_lid();}
module outlet_mount_bridge() {
    // Exported flat, z=0..6. Installed translation is z=-6.
    difference(){
        union(){
            linear_extrude(3){
                capsule([-26,8],[26,8],8);
                for(s=[-1,1])capsule([s*26,8],[s*15,-5],8);
            }
            for(x=[-26,26])translate([x,8,0])cylinder(d=8,h=6);
        }
        for(x=[-26,26])hole_at([x,8],3.5,-eps,6+2*eps);
        for(x=[-15,15])hole_at([x,-5],3.3,-eps,3+2*eps);
    }
}
module splice() {
    difference(){
        linear_extrude(splice_t)rr2(38,36,2);
        for(x=[-14,14])for(y=[-10,10])hole_at([x,y],3.3,-eps,splice_t+2*eps);
    }
}
module core_guide() {
    difference(){
        linear_extrude(guide_t)rr2(16,10,1);
        // Square through-bore follows the measured core, independently of the base.
        core_cut(guide_core_socket, guide_t);
        for(x=[-guide_mount_pitch/2,guide_mount_pitch/2])
            hole_at([x,0],3.3,-eps,guide_t+2*eps);
        // Horizontal nylon/brass M3 set screw. Hand-tap this pilot after print.
        translate([0,-5-eps,guide_t/2])cylinder_y(2.6,5+eps);
    }
}
module core_guides() {for(i=[0:11])translate([20*(i%4),14*floor(i/4),0])core_guide();}
module dummy_plug() {
    // 3.20 mm stem enters the printed 3.30 mm square socket from below.
    // When the 1.5 mm flange bears against the underside (z=0 in assembly),
    // exactly 6.0 mm of stem fills the floor; its face is flush at z=base_t.
    sz=core_socket-dummy_fit_clear;
    union(){
        translate([-3,-3,0])cube([6,6,1.5]);
        translate([-sz/2,-sz/2,1.5-eps])cube([sz,sz,base_t+eps]);
    }
}
module alignment_pins(){for(x=[0,7])translate([x,0,0]){
    cylinder(d=2.95,h=9.6);translate([0,0,9.6])cylinder(d1=2.95,d2=2.3,h=.4);}}
module collection_cup(){difference(){
    linear_extrude(35)rr2(60,50,4);
    translate([0,0,2.4])linear_extrude(35)rr2(55.2,45.2,2);
}}

// Small fit-only coupon: same LED pocket and separate lead exits as the base.
// Left-to-right flange bores: 4.0, 4.1, 4.2 mm; core sockets: 3.1, 3.2, 3.3 mm.
// No ball corridor, cover, or magnetic-function test on this part.
module fit_coupon() {
    difference(){
        translate([0,6.5,top_z/2])cube([30,23,top_z],center=true);
        for(i=[0:2])translate([-9+9*i,0,0]){
            sensor_plus_cut(4.0+0.1*i);
        }
        for(i=[0:2])translate([-9+9*i,-1.5,0])core_cut(3.1+.1*i);
    }
}

module core_visual() {color("Silver")translate([-core_side/2,-core_side/2,base_t-100])cube([core_side,core_side,100]);}
module led_visual() {
    color("DarkRed")translate([0,sensor_front,base_t+beam_z])cylinder_y(led_body_d,led_body_len);
    color("DimGray")translate([0,flange_start,base_t+beam_z])cylinder_y(led_flange_d,led_flange_len);
    color("Gold")for(x=[-led_pin_pitch/2,led_pin_pitch/2]) {
        translate([x,tail_start,base_t+beam_z])cylinder_y(.5,pin_y-tail_start);
        translate([x,pin_y,-4])cylinder(d=.5,h=base_t+beam_z+4);
    }
}
module gate_installed(theta=gate_preview_angle) {
    lift=crank_r*(sin(theta)+sin(gate_angle_limit));
    translate([0,feed_gate_y+gate_t/2,gate_closed_z+lift])
        rotate([90,0,0])gate_flat();
}
module servo_visual(theta=gate_preview_angle) {
    // Nominal visual only; ear depth and spline/horn differ across SG90 clones.
    color("RoyalBlue",.65)translate([servo_body_cx-servo_body_l/2,servo_plate_y-4,
                                     servo_axis_z-servo_body_w/2])cube([servo_body_l,22,servo_body_w]);
    color("White")translate([0,feed_gate_y+4,servo_axis_z])rotate([90,0,0])
        linear_extrude(1.6)capsule([0,0],[crank_r*cos(theta),crank_r*sin(theta)],4);
    color("Silver")translate([crank_r*cos(theta),feed_gate_y-2,
                              servo_axis_z+crank_r*sin(theta)])cylinder_y(gate_pin_d,6);
}
module gate_mechanism_preview(){
    color("SteelBlue")intersection(){feeder();translate([-25,0,0])cube([50,60,top_z]);}
    color("DarkCyan")translate([0,0,top_z])gate_guide_cap();
    color("Orange")servo_bracket_installed();
    color("OrangeRed")gate_installed();
    servo_visual();
}
module receiver_preview(){
    color("DarkCyan")receiver_installed();
    color("LightSkyBlue")receiver_lid_installed();
    color("Orange")translate([0,0,-6])outlet_mount_bridge();
}
module assembly(){
    color("SlateGray")base();
    translate([0,plate_top,0])color("SteelBlue")feeder();
    translate([0,plate_top,top_z])color("DarkCyan")return_inlet_cap();
    translate([0,plate_bottom,0])receiver_preview();
    translate([0,plate_top,top_z])color("DarkCyan")gate_guide_cap();
    translate([0,plate_top,0])color("Orange")servo_bracket_installed();
    translate([0,plate_top,0])servo_visual();
    translate([0,plate_top,-splice_t])color("Orange")splice();
    if(show_lids){
        color("LightSkyBlue",.25)translate([0,0,top_z])linear_extrude(lid_t)main_lid_2d();
        color("LightSkyBlue",.25)translate([0,plate_top,top_z])linear_extrude(lid_t)feeder_lid_2d();
    }
    translate([0,plate_top,0])color("OrangeRed")gate_installed();
    for(i=[0:11]){
        edge_at(i,patch_s){core_visual();translate([0,0,-guide_t])color("Orange")core_guide();}
        edge_at(i,sensor_from_start){led_visual();mirror([0,1,0])led_visual();}
    }
}
module layout2d(){difference(){main_outline();path_2d();}}

echo(str("BASE = ",plate_w," x ",plate_h," x ",top_z," mm; A1 mini fits"));
echo(str("FEEDER = ",feed_w," x ",feed_L," x ",top_z," mm; separate print"));
echo(str("12 edges / 9 nodes; each node-to-node = ",edge_L," mm; W=",W," H=",H));
echo(str("IR centre s=",sensor_from_start,"; core centre s=",patch_s,"; IR z=",beam_z));
echo(str("24 LED pockets; 48 SEPARATE pin holes d=",lead_hole_d,"; inter-hole web=",led_pin_pitch-lead_hole_d));
echo(str("Nominal steel patch ",core_side," square; printed clearance socket ",core_socket," square"));

if(part=="base")base();
else if(part=="assembly")assembly();
else if(part=="gate_preview")gate_mechanism_preview();
else if(part=="receiver_preview")receiver_preview();
else if(part=="mounts_preview"){color("SlateGray")base();color("Orange")cheeks_installed();}
else if(part=="drive_cheek")tilt_cheek(true);
else if(part=="support_cheek")tilt_cheek(false);
else if(part=="motor_mount_plate")motor_mount_plate();
else if(part=="feeder")feeder();
else if(part=="gate")gate_flat();
else if(part=="gate_guide_cap")gate_guide_cap();
else if(part=="servo_gate_bracket")servo_gate_bracket();
else if(part=="return_inlet_cap")return_inlet_cap();
else if(part=="outlet_receiver")outlet_receiver();
else if(part=="outlet_receiver_lid")outlet_receiver_lid();
else if(part=="outlet_mount_bridge")outlet_mount_bridge();
else if(part=="splice")splice();
else if(part=="core_guide")core_guide();
else if(part=="core_guides")core_guides();
else if(part=="dummy_plug")dummy_plug();
else if(part=="fit_coupon")fit_coupon();
else if(part=="collection_cup")collection_cup();
else if(part=="alignment_pins")alignment_pins();
else if(part=="main_lid2d")main_lid_2d();
else if(part=="feeder_lid2d")feeder_lid_2d();
else if(part=="main_lid")linear_extrude(lid_t)main_lid_2d();
else if(part=="feeder_lid")linear_extrude(lid_t)feeder_lid_2d();
else if(part=="layout2d")layout2d();
else assert(false,str("Unknown part: ",part));
