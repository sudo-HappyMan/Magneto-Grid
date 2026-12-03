use <../magneto_grid_v2.scad>
union(){ translate([100,100,100])cube(1);

      for(theta=[-30:10:30]) intersection(){
        gate_installed(theta);
        union(){
          feeder();
          translate([0,0,9.8])gate_guide_cap();
          servo_bracket_installed();
          translate([0,0,9.8])linear_extrude(3)feeder_lid_2d();
        }
      }
    
}
