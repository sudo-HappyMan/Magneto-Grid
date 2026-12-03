use <../magneto_grid_v2.scad>
union(){ translate([100,100,100])cube(1);

      union(){
        // Exclude intended mating faces with 0.01 mm numerical separation.
        intersection(){receiver_installed();translate([0,0,-.01])receiver_lid_installed();}
        intersection(){receiver_lid_installed();translate([0,0,-6.01])outlet_mount_bridge();}
        intersection(){
          intersection(){translate([0,140,0])base();
                        translate([-100,.01,.01])cube([200,200,20]);}
          union(){receiver_installed();receiver_lid_installed();
                  translate([0,0,-6])outlet_mount_bridge();}
        }
      }
    
}
