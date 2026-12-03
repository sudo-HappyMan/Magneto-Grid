// Open this file to print one underside square-core guide directly.
// Edit the core side and clearance below before exporting an STL.
use <magneto_grid_v2.scad>;

guide_core_side = 3.00;   // Measured side of your square steel core, in mm.
guide_core_clear = 0.30; // Total added clearance; opening = side + clearance.
guide_t = 12;            // Support length below the printed base, in mm.

core_guide();
