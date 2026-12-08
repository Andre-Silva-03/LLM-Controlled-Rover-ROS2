cd /home/ws/ugv_ws/src/ugv_else/apriltag_ros/apriltag/
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
sudo cmake --install build