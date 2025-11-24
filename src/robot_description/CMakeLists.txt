cmake_minimum_required(VERSION 3.8)
project(robot_description)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclpy REQUIRED)  

# Install URDF, meshes, launch, etc.
install(
  DIRECTORY meshes urdf launch rviz models worlds photos
  DESTINATION share/${PROJECT_NAME}
)

ament_package()