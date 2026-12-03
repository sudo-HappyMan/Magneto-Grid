# MAGNETO-GRID v2: print and assembly notes

This is a CAD-checked starting prototype, not a physically validated apparatus.
Source: `magneto_grid_v2.scad` (OpenSCAD 2021.01 or later). Units are millimetres.
The topology and corridor IDs follow Figure 7 of the supplied research proposal.

## Start here

1. The tested coupon fit was the rightmost 3.3 mm square core socket and rightmost 4.2 mm LED flange recess. These sizes are now the chassis defaults.
2. Test the real emitter AND receiver packages. The compact 30 x 23 x 9.8 mm coupon has three LED pockets with 4.0, 4.1, and 4.2 mm flange recesses, plus three separate square core sockets of 3.1, 3.2, and 3.3 mm. Sizes run left to right in both rows. Each LED pocket has two separate pin holes. This is a fit test only: it has no corridor, lid, or magnetic-function station.
3. Adjust `led_body_len`, `led_flange_len`, `led_flange_clear`, `core_clear`, and `led_pin_pitch` in the source if the actual components differ. The defaults assume a 3 x 3 mm core, a 3 mm LED body, a 4 mm flange, and 2.54 mm lead pitch. Width alone does not specify the entire LED package.
4. Export any changed part with F6 then File > Export > STL. The supplied STLs match the documented defaults. Run `build.py` to regenerate all outputs using the installed Windows OpenSCAD executable, or select each part manually in OpenSCAD.
5. Print the chassis and feeder separately. Never scale the STLs to fit: that also changes the ball channels and sockets.

## Dimensions and deliberate changes from the earlier discussion

| Feature | Nominal geometry |
| --- | --- |
| Main chassis | 160 x 174 x 9.8 mm |
| Separate feeder | 40 x 152 x 9.8 mm |
| Assembled plate + feeder length | 326 mm; support the feeder as well as the chassis |
| Floor thickness | 6.0 mm |
| Straight corridor width | 10.40 mm |
| Floor-to-cover gap | 3.80 mm |
| Balls | 3.00 mm spheres |
| Corridors | 12, each 40.00 mm between node centres |
| Junctions | 9, diamond topology; edges at 45 degrees to downhill |
| IR station | 18.0 mm from each upstream node centre |
| Beam axis | Nominally 1.50 mm above ball floor |
| Core patch centre | 26.0 mm from upstream node; 14.0 mm before downstream node |
| Steel face | 3.00 x 3.00 mm, supplied by the installed core |
| Printed core socket | 3.30 x 3.30 mm, including 0.30 mm total fit clearance; tested coupon fit |
| LED flange recess | 4.20 mm (4.00 mm flange + 0.20 mm total clearance); tested coupon fit |
| LED body saddle | 3.25 mm; body length default 4.50 mm |
| Lead exits | Two 1.30 mm holes per component, on 2.54 mm centres |
| Lead-hole divider | 1.24 mm between hole edges; separate grooves above |
| Total IR components | 12 emitters + 12 receivers; 48 individual lead exits |
| Clear lids | 3 mm acrylic; one main lid and one feeder service cover; gate cap is printed |

The preliminary 25 mm corridors were too crowded for these complete LED pockets and their individual lead routes. The manufactured model therefore uses 40 mm corridors. The main network still fits the A1 mini's 180 x 180 mm build area as ONE part, avoiding seams in its internal corridors. The closest core centres are approximately 19.80 mm apart in this layout. This replaces the earlier assumed 17.7 mm spacing; it is not a measured magnetic-isolation guarantee.

The magnetic sockets are downstream of the IR stations but remain outside the junction blends. Moving them closer to merging nodes can collide the underside guide blocks or bring coils closer together. Do not move them without repeating clearance checks.

The dummy-plug STL contains **one plug**, which you can duplicate in Bambu Studio. The printed base has 3.30 mm square core sockets through its 6.0 mm floor. `dummy_fit_clear=0.10` makes the plug stem 3.20 mm square, leaving 0.05 mm nominal clearance on each side. Its 1.5 mm flange rests against the underside, placing the stem face flush with the ball floor. Check the first printed plug by hand; adjust `dummy_fit_clear` and re-export if the actual socket prints smaller or looser than nominal. Secure a loose plug from underneath so it cannot lift into the ball path.

Printed width and height are nominal. This model does not establish the proposal's +/-0.02 mm manufacturing tolerance. Measure the finished channels and actual acrylic gap. Junction rounding is local; width is preserved on straight segments.

## Parts to print and covers to cut

| File in stl/ | Quantity | Use |
| --- | --- | --- |
| fit_coupon.stl | 1 first | Compact LED and core fit test; 30 x 23 mm footprint |
| base.stl | 1 | Complete main network with printed sidewalls |
| feeder.stl | 1 | Feeder with widened return inlet and SG90 bracket holes |
| gate.stl | 1 | 2 mm blade with horizontal slot for the servo horn pin |
| gate_guide_cap.stl | 1 | Printed gate roof and raised blade guides |
| servo_gate_bracket.stl | 1 | Upright frame for SG90 ears, four adjustable mounting feet holes |
| return_inlet_cap.stl | 1 | Feeder tube socket; four flange holes and four radial screw pilots |
| outlet_receiver.stl | 1 | Compact 40 x 38 x 18 mm body, closed top, bottom funnel opening |
| outlet_receiver_lid.stl | 1 | Removable BOTTOM plate and downward tube socket; four flange holes and four radial pilots |
| outlet_mount_bridge.stl | 1 | Separate bracket joining receiver to existing base holes |
| splice.stl | 1 | Underside joint between feeder and base |
| alignment_pins.stl | 1 set | Two printed 2.95 mm alignment pins; 3 mm nonmagnetic rods are an alternative |
| core_guide.stl | As needed | One underside guide for a square core |
| core_guides.stl | 1 set | Twelve underside core guides, already laid out together |
| dummy_plug.stl | Duplicate as needed in the slicer | ONE plug for a 3.30 mm square base socket; 3.20 mm stem and 6 mm flange |
| collection_cup.stl | optional | Earlier freestanding cup; the closed-loop build uses the outlet receiver |
| drive_cheek.stl | 1 later | Bolt-on moving drive interface with NEMA17-pattern adapter holes |
| support_cheek.stl | 1 later | Opposite moving interface with 5.2 mm axis clearance hole |
| motor_mount_plate.stl | 1 later | Stationary NEMA17 motor face plate; attaches to future stand |

The square-core guide is a separate **16 x 10 x 12 mm** part with a square
through-bore that fastens beneath an existing core socket. To resize its bore
for a measured core, edit
`guide_core_side` in `magneto_grid_v2.scad` (currently 3.00 mm); the printed
opening is `guide_core_side + guide_core_clear` (currently 3.30 mm). `guide_t`
changes its support length below the base. Select `part="core_guide"` to export
one or `part="core_guides"` for twelve. These guide settings do not resize the
already-printed base's 3.30 mm socket; check that the core still fits that
socket. Two M3 fasteners use the existing blind underside pilots, and the
side-facing 2.6 mm pilot accepts a hand-tapped M3 set screw.
Alternatively, open `core_guide_print.scad` directly: it shows one guide without
using the long part dropdown, and exposes the same three guide dimensions at
the top of that file.

Cut `templates/main_lid2d.svg` from 3 mm clear acrylic at 1:1 scale.
Use the updated template: it has camera-foot windows and open side notches for tilt-mount washers.
Cut the REVISED `templates/feeder_lid2d.svg` at 1:1: it now contains ONE clear service cover, y=24.2 to 124 mm, with side notches for servo feet. The downstream 24 mm is covered by `gate_guide_cap.stl`. The printed return inlet cap covers y=124 to 152 mm. Laser kerf compensation belongs in the cutting setup. The new feeder, gate, guide cap and acrylic template are a matched set; do not mix them with the previous cord-gate files.
Check the SVG import scale: main cover must be 160 x 174 mm. Opaque printed lids prevent overhead video and are not the intended covers.

## Printing

- Print the base, feeder, coupon, splice, guides and cup in their exported orientations, with their flat bottoms on the bed. The blade is exported lying flat. Do not rotate the base onto an edge.
- New receiver exports with its CLOSED ROOF on the bed; its bottom opening faces up during printing. Both tube connector plates print flange-down/socket-up. The upright servo frame exports front-face-down, so its feet grow upward; the bridge and guide cap also print in their supplied orientations. The receiver's internal slope is about 35 degrees from vertical at the default 16 mm bore. Inspect the small inlet bridge and screw bores in the slicer. Keep support material out of the ball path.
- A sensible starting setup is a 0.4 mm nozzle, 0.16 mm layers, four wall loops, six top/bottom layers, and 20-30% infill. Confirm small-hole quality on the coupon. Use a 2 mm brim if needed on the base; 174 + 2 + 2 = 178 mm.
- Top-open LED saddles need no support. The 1.2 mm optical windows and small horizontal pilot holes have short spans; inspect them and clear stringing carefully. Avoid generated support inside the ball paths.
- Use a stable nonmagnetic filament. Keep coil temperature within the chosen filament's limits. A rough or warped floor can produce uncontrolled clogs; finish the floor and then remeasure the gap. Do not use smoothing or scaling that unpredictably changes W.
- Clean the bed and verify the base is flat. The acrylic must sit on the printed top surfaces without bowing. Tighten cover fasteners gently and evenly.

## Bottom receiver, screw-retained tube and direct SG90 gate (2026-11-06)

The main base is already printed. The revised feeder is still 40 x 152 x 9.8 mm, but its gate slot, cap holes and servo holes have changed. Use this revision's feeder STL and cover template. The previous package is retained in `revisions/before_bottom_receiver_revision.zip`.

### Smaller receiver and tube connectors

The receiver BODY is 40 x 38 x 18 mm; the previous body including its tab was 60 x 62 x 28 mm. Its lid/socket adds 15 mm below it. The separate bridge still spans 60 mm to reach the existing base holes. The top is solid. The removable bottom plate carries the tube socket pointing BELOW the board, and the internal bowl slopes down to its bore. The 10.8 x 4.2 mm rear inlet meets the base outlet at global y=-140 mm.

Both sockets fit the confirmed **20 mm tube OD** with **20.3 mm nominal socket diameter**. Each has **four 2.6 mm radial M3 tap pilots at 90-degree spacing**, 6 mm from the socket flange, plus **four flange mounting holes**. Hand-tap the radial pilots for M3. Use blunt nylon screws, approximately M3 x 4-6 mm, gently against the tube exterior; stop when retained. Do not drive screws through the tube wall or into the ball bore. Brace the tube on the rotating frame so the connectors do not carry its full bending load. Seal flange and tube joints after checking fit.

The tube ID remains an UNMEASURED 16 mm assumption. Set `return_tube_id` to the actual bore before printing the connectors AND receiver body, because the funnel now matches that bore. `return_tube_od`, `return_socket_clear`, `return_socket_wall`, `return_socket_h` and `return_clamp_pilot` control the other tube features. Increasing OD may require a larger feeder cap; the source guards against a socket larger than its plate.

Receiver assembly, in order:

1. Place the socket plate underneath the body, socket downward. Align its four holes (local x=+/-15, y=-33 and -5) with the four 2.6 mm pilots in the body. The seam is at z=0; plate occupies z=-3 to 0.
2. Place the bridge beneath the plate at the pair closest to the base, x=+/-15, y=-5. The two taller bridge pads go under the EXISTING base holes at x=+/-26, y=-132 global. The pads take up the 3 mm offset between the base and receiver plate undersides.
3. Use approximately M3 x 8-10 mm at the two outer lid holes, M3 x 12 mm through bridge + plate into the receiver, and M3 x 25 mm through bridge pads + base + acrylic with washers and nuts. Check actual engagement: body pilots are 8 mm deep; screws must not bottom out. Seal the receiver mouth against the base edge without introducing a lip into the ball path.
4. The feeder connector uses four M3 through-bolts at x=+/-16, y=128 and 148 in FEEDER coordinates. These positions clear the wider socket and screw heads.

The smaller bowl has roughly 8 mL internal space before the inlet passage. This is not a validated batch capacity. At the trial angle balls now drain into the tube, so the low part of the return loop must hold the batch below the network outlet. Test the full batch for backpressure. Tube routing, bend radius and the reset angles still need physical testing; changing gravity alone does not guarantee that every part of the loop empties.

### Positively driven sliding gate

The SG90's supplied plastic horn carries an M2 follower pin **5 mm from the shaft centre**. The pin slides sideways in the blade's horizontal slot while driving the blade vertically. A printed cap guides the blade; the servo drives both opening and closing throughout rotation. No printed spline, cord or return spring is used.

Nominal geometry: 2 mm blade thickness; 2.35 mm guide gap; 13.2 mm blade stem width; 2.5 mm follower slot width; horn angles -30 to +30 degrees relative to horizontal. The resulting travel is **5.0 mm**. Closed blade bottom is z=5.7 mm; fully open it is z=10.7 mm, **0.9 mm above the channel roof**. The guide remains engaged over the full stroke. The 0.3 mm floor recess keeps the closed blade below the ball floor.

The [TowerPro SG90 specification](https://towerpro.com.tw/product/sg90-7/) gives a nominal 23 x 12.2 x 29 mm envelope. This model uses that body size, an adjustable ear mounting frame and provisional 27.5 mm ear pitch / 6.1 mm shaft offset. Measure the actual servo's ears and shaft: clones vary. `servo_body_l`, `servo_body_w`, `servo_window_clear`, `servo_ear_pitch`, `servo_shaft_offset` and `servo_plate_y` are the relevant CAD settings.

Gate assembly:

1. Bolt the printed guide cap to the feeder with four M3 through-fasteners at x=+/-15, y=4 and 18. Insert the blade from above; it must slide freely by hand before connecting the servo. Remove burrs without widening the gate enough to admit a 3 mm ball.
2. Seat the servo bracket feet directly on the feeder, through the service-cover notches. Use four M3 bolts, washers and nuts at x=+/-15, y=32 and 44. The slots allow adjustment along the feeder. From the nominal position, move the frame upstream by up to about 2 mm as needed; moving it downstream can hit the printed guide cap. Nominal foot stack is 13.8 mm; M3 x 20 mm is a starting bolt length.
3. Install the servo through the upright frame, shaft horizontal along the feeder and horn facing downstream toward the blade. Fasten its ears to the 2.4 x 5 mm slots with two M2 screws, washers and nuts. The shaft should be at x=0, z=22.5 mm. Use the slots to align the real shaft height before tightening.
4. Centre the servo electrically, then attach its ORIGINAL horn approximately horizontal toward positive x. Select or drill a 2 mm hole exactly 5 mm from its shaft centre. Use an M2 screw as the follower through the horizontal blade slot, retained with washers and a locking nut. A smooth sleeve on the screw makes a better bearing than exposed threads. Do not clamp the blade: leave about 0.2-0.3 mm axial play so the pin slides freely. Choose approximately M2 x 8-12 mm to suit the actual horn/washer stack, and space the horn/pin so the blade is not bent forward or backward.
5. Initially test a small angular movement with no balls. Calibrate the closed and open positions around centre (nominally centre +/-30 degrees; direction depends on servo installation). Do not assume universal Arduino angle or pulse-width limits. The blade must clear the entire channel when open and close without pushing hard against its floor stop. Never force it through a bead: close only when the gate area is empty.

Use a positional SG90, its matching horn and horn-retaining screw. The servo needs an appropriately rated regulated supply and a common logic ground. Check the complete gate stroke with a full batch and at the reset orientations before automated trials. The model has no gate-position feedback; servo commands alone do not prove that a jammed blade moved.

The current motor cheeks remain mounting provisions for a later rotation stand. Support and balance the feeder, loop and receiver on that stand and verify the full swept volume of tubes and wiring.

## Camera and rotation mounting provisions (2026-11-02 revision)

The main base remains 160 x 174 x 9.8 mm. Added holes occupy the outer solid margins, clear of channels, LED pockets, lead exits and core guides. Coordinates below are the model coordinates: J0=(0,0), y uphill, z=0 underside. These provisions are for a later camera arm and supported tilt stand; they are not a complete rotating mechanism.

| Interface | Location and sizes |
| --- | --- |
| Camera bridge feet | Four through slots, 3.4 x 8 mm overall, centred at x=+/-48, y=5 and 19. M3 through bolts, washers and nuts. Two foot centres 96 mm apart; two bolts per foot resist twisting. |
| Tilt side attachments | Four through slots, 4.4 x 10 mm overall, centred at x=+/-73, y=-35 and -88. M4 through bolts with washers and nuts. Slots adjust along y. |
| Installed cheek axis | Parallel to x, y=-61.5, z=-30; outer side faces at x=+/-86. Both cheeks must shift together in the slots to preserve coaxial alignment. |
| Drive cheek | Four 3.4 x 5.4 mm slots on a nominal 31 x 31 mm NEMA17 pattern, with 22.4 mm centre clearance, for the later drive/hub adapter. |
| Opposite cheek | 5.2 mm closed axis clearance hole for a nominal 5 mm stub shaft; four 3.4 mm adapter holes on a 24 x 24 mm square. |
| Stationary motor plate | 64 x 48 x 5 mm; NEMA17 face pattern and 22.4 mm pilot clearance; outer M4 slots attach it to the future stationary stand. |

The two side cheeks print separately, flat on their large outside faces, in the supplied STL orientations. Each measures 70 x 60 x 22 mm in printing orientation. Their flanges bolt beneath the base with gussets toward the underside. Start with M4 x 25 mm bolts, washers and nuts, checking actual hardware stack length. The 8 mm flange access opening clears the existing cover fastener at y=-70. Camera feet and tilt washers seat on exposed printed plastic through the acrylic windows/notches; do not transfer camera weight through the acrylic.

The 42-40 motor has a nominal 42 mm frame and 40 mm body length. The supplied face pattern assumes a conventional NEMA17 motor with 31 mm mounting pitch and 22 mm locating boss. Measure the actual salvaged motor, shaft, and usable shaft length before printing the motor parts; some Ender motors have a press-fit gear. A printer lead screw is not the assumed 5 mm stub shaft. Relevant parameters are grouped under `Camera and tilt mounting provisions` in the SCAD source.
Reference for the nominal NEMA17 interface (not confirmation of your salvaged motor): [manufacturer dimensional drawing](https://www.omc-stepperonline.com/download/17HS16-2004S1.pdf).

Intended motion chain: stationary stand -> motor body -> coupling and supported rotating shaft -> retained hub/adapter -> drive cheek -> base. The opposite cheek connects to a retained stub shaft and a bearing on the stationary stand. The clearance holes alone neither clamp a shaft nor serve as a bearing. Design the bearing supports, drive adapter, shaft retention and coupling after measuring the hardware. Do not bolt the motor body to the moving cheek and assume that turning its shaft will rotate the same cheek. The NEMA-pattern holes in that cheek accommodate a future adapter, while the separate motor plate holds the stationary motor.

No shaft crosses beneath the channel network: the two side supports use stub shafts, leaving the long electromagnet cores clear. Support the frame load on bearings rather than making the motor shaft the sole structural support. The camera arm should move with the base and aim normal to the channel plane; its height depends on camera field of view. Balance the completed feeder, return loop, camera and coil about the rotation axis before choosing gearing. Ender motor torque and direct-drive suitability have not been established. Provide at least 110 mm clearance behind the board and check the full swept volume before motor operation.

`part="mounts_preview"` shows the base and installed cheeks; `part="base"` exports only the printable base. The base can be printed now; the side interfaces can be adjusted/reprinted later without changing the base. Use 5-6 walls and at least 30% infill for these load-bearing brackets as a starting point, then test them under the actual load. The reduced-material base profile has not been load-tested with a cantilevered camera.

## IR installation

The 24 component pockets face in pairs across the local channel. Each component lies horizontally; its dome faces the small optical window, and the larger flange sits in the wider rear recess. The curved saddle supports the 3 mm body. The acrylic retains the component vertically.

Rotate the package so the leads are side by side along the corridor direction. Carefully bend each lead downward into its OWN rear groove and hole, keeping strain away from the epoxy body. The central plastic rib separates the lead routes. Make insulated connections below the board; the divider does not insulate bare solder joints beneath the print. If retention is loose, use a small removable shim behind the flange rather than distorting the rail or putting adhesive on the optical face.

Use small matching 3 mm receivers as well as emitters. A differently shaped receiver needs its own dimensions checked on the coupon. Verify every beam with a stationary 3 mm ball before placing the full cover. Record raw state transitions: these stations indicate occupancy/timing, not guaranteed individual counts during dense flow.

## Core installation

All twelve square sockets are THROUGH openings. A 3 mm ball can fall into an unfilled socket. Fit the steel core or a secured dummy plug in EVERY socket before loading balls.

Insert each core from below. Its polished end must be flush with the ball floor at z=6.0 mm, not with the top of the printed rails at z=9.8 mm. Set it using a flat strip resting on the actual channel floor on either side of the socket, then tighten the guide. A protruding face creates a mechanical obstruction; a recessed face creates a pit. Start with a flushness target within 0.05-0.10 mm and check balls roll over the unpowered face freely.

Each 16 x 10 x 6 mm guide fixes under the plate with two M3 x 8 mm screws, into the 2.6 mm blind pilots. There is 2 mm nominal engagement with that screw length; these supports carry only the small coil/core assembly. Hand-tap if required, use low torque, and do not substitute longer screws that could break through the floor. A short nylon or brass M3 set screw enters the guide's horizontal pilot to clamp the core. Place screw heads where they do not obstruct nearby leads.

The optional dummy plugs have an underside flange and a stem equal to the floor thickness. Seat the flange against the underside and retain it with removable tape below the board. Check its top is flush. They are nonmagnetic blanks; they are not substitutes for steel cores in an active test.

Allow at least approximately 110 mm clear space normal to the underside for the 100 mm cores, their coils and wiring. Keep supports at the perimeter and support the loaded feeder. The previous Y-junction stand is not included/reused because it would not provide the necessary rear clearance. This package is the chassis/feed assembly, not a complete 40 degree support frame. Avoid a common steel support touching multiple cores. Measure coil envelopes before assembling all twelve; planar core spacing alone does not verify their fit or magnetic cross-talk.

## Loading cassette, joint and reset

Align the feeder bottom edge with the main plate's upstream edge. Both ball floors are at z=6 and both channel widths are 10.4 mm. Install the two horizontal alignment pins and the underside splice. Four M3 x 6 mm screws through the 3 mm splice engage its 2.6 mm blind pilots. Check the seam for a step or gap before running balls; gently finish and shim the joint as required.

Use four M3 through fasteners for the printed guide cap and four for the clear service cover. The main cover uses 16 through fasteners. M3 x 18 or 20 mm fasteners with washers and nuts suit the nominal 12.8 mm plate-plus-cover stack; check actual hardware. Brass/nylon hardware near the channels avoids adding magnetic steel close to the cores. Do not overtighten acrylic.

With the gate closed, initially load the system through the service cover, then close and seal it for return-loop testing. The upstream storage section provides approximately 130 mm useful queue length; establish its actual capacity experimentally. At the 40 degree trial orientation, the SG90 must raise the blade fully before balls are released. The combined feeder outlet/main inlet provides a 44 mm approach from the gate centre to J0.

This is a batch-release feeder, not a motorized rate-controlled hopper or constant-head recirculator. It improves access and removes a deep heap directly at the first split. It does not guarantee absence of entrance arches or a constant flow rate. Test unpowered full-batch releases and record inlet behavior. Do not partially close the gate to throttle balls: that creates a new constriction.

After a run, capture the retained-ball image while the magnet still holds the clog. Then switch off the magnet and rotate to the experimentally verified reset angle. Keep the gate open if retained network balls must cross it back into the feeder. Once all balls are upstream and the blade area is empty, close the gate before returning to the trial angle. Monitor the chamber, tube and feeder until all balls have returned; stop automation if any remain trapped. The older collection cup is not used in the closed-loop configuration.

## Topology and data IDs

Coordinates use x rightward and y uphill; J0 is (0,0). Let a=40/sqrt(2)=28.284 mm.

| Row | Nodes |
| --- | --- |
| 0 | J0=(0,0) |
| 1 | J1=(-a,-a), J2=(a,-a) |
| 2 | J3=(-2a,-2a), J4=(0,-2a), J5=(2a,-2a) |
| 3 | J6=(-a,-3a), J7=(a,-3a) |
| 4 | J8=(0,-4a) |

Corridor IDs: 1 J0->J2; 2 J1->J4; 3 J3->J6; 4 J2->J5;
5 J4->J7; 6 J6->J8; 7 J0->J1; 8 J1->J3;
9 J2->J4; 10 J4->J6; 11 J5->J7; 12 J7->J8.

The CAD has one IR pair and one core socket on each of these twelve edges.
The magnetic floor patch produces a local pinning field; the proposal's uniform transverse-field calibration does not carry over automatically. Test capture, bypass, release, and adjacent-channel effects on a working corridor before relying on the twelve-actuator assembly. The compact coupon checks component fit only.

## Verification and reproducibility

`build.py` exports each manufacturing model with OpenSCAD's CGAL renderer and saves logs in `logs/`. `export_report.json` records success. `geometry_check.py` checks sensor-envelope separation from neighboring lanes and pockets, guide separation, and clearance to lead exits. `geometry_check.py --mesh` checks STL edge incidence, degenerate triangles, volume and the 180 mm build envelope, saving `mesh_report.json`.

`mechanism_check.py` checks solid intersections at seven gate positions, receiver/lid/bridge/base mating, and a 3 mm sphere at selected positions along the receiver passage. It excludes a 0.01 mm contact layer at intended receiver mating faces to distinguish surface contact from overlap. Results go to `mechanism_report.json`, with reproducible SCAD checks in `checks/`. This is a nominal CAD check, not continuous collision certification or a granular-flow experiment. Preview images show closed/open gate positions and the receiver underside in `renders/`.

These are CAD/mesh checks. They do not verify printer tolerances, resin/filament shrinkage, camera counts, actual electronic package dimensions, magnetic force or natural clog probability. The coupon and coil-off trials resolve those physical uncertainties.

References: supplied MAGNETO-GRID research proposal (Fig. 7 and Sections 4/6); supplied Y-junction OpenSCAD reference; Bambu Lab A1 mini official quick-start guide (180 x 180 x 180 mm build volume).
