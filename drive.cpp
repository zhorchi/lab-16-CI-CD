#include <gazebo/common/Events.hh>
#include <gazebo/gazebo.hh>
#include <gazebo/physics/physics.hh>
#include <iostream>

int main(int argc, char **argv) {
  if (argc != 3) return 2;
  double speed = std::stod(argv[1]);
  double drag = std::stod(argv[2]);
  gazebo::setupServer(1, argv);
  auto world = gazebo::loadWorld("/sim/case.world");
  if (!world) return 4;
  auto robot = world->ModelByName("robot");
  if (!robot) return 5;
  auto body = robot->GetLink("body");
  if (!body) return 6;
  double t = 0, x = 0;
  auto connection = gazebo::event::Events::ConnectWorldUpdateBegin(
      [&](const gazebo::common::UpdateInfo &info) {
        if (x >= 5) return;
        t = info.simTime.Double();
        x = body->WorldPose().Pos().X();
        double v = body->WorldLinearVel().X();
        double force = 5 * (speed - v) - drag * v;
        body->SetForce(ignition::math::Vector3d(force, 0, 0));
      });
  world->SetPaused(false);
  gazebo::runWorld(world, 1200);
  std::cout << "RESULT " << t << " " << x << std::endl;
  connection.reset();
  gazebo::shutdown();
}
