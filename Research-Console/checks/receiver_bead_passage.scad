use <../magneto_grid_v2.scad>
union(){ translate([100,100,100])cube(1);

      intersection(){
        union(){
          for(y=[0,-6,-12,-19])translate([0,y,7.5])sphere(d=3,$fn=32);
          for(z=[5,0,-6,-12,-18])translate([0,-19,z])sphere(d=3,$fn=32);
        }
        union(){receiver_installed();receiver_lid_installed();
                translate([0,0,-6])outlet_mount_bridge();}
      }
    
}
