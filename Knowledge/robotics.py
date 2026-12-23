
class RoboticsKnowledge:

    def __init__(self):

        self.components = {

            "sensors": {

                "function": (
                    "Sensors collect information about a robot's "
                    "surroundings, position and movement. "
                    "The controller uses this information "
                    "to make decisions."
                ),

                "purpose": (
                    "Sensors are important because they allow "
                    "robots to detect their surroundings, identify "
                    "changes and respond to external conditions. "
                    "They provide information that helps the "
                    "controller make informed decisions."
                ),

                "process": (
                    "A sensor detects a physical condition and converts "
                    "it into a signal. The controller processes the "
                    "information to determine an appropriate response."
                ),

                "classification": (
                    "Common robot sensors include distance sensors, "
                    "proximity sensors, cameras, encoders, motion sensors "
                    "and temperature sensors."
                ),

                "example": (
                    "An ultrasonic distance sensor can detect an obstacle "
                    "in front of a mobile robot. The controller can use "
                    "the measurement to decide whether to stop."
                ),

                "comparison": (
                    "Different sensors measure different conditions. "
                    "Distance sensors measure separation, motion sensors "
                    "detect movement, and temperature sensors measure heat."
                ),

                "follow_up": (
                    "We can explore sensor construction, signal processing, "
                    "accuracy and communication with a robot controller."
                )
            },

            "motors": {

                "function": (
                    "Motors convert electrical energy into mechanical "
                    "movement. They drive wheels, joints and other "
                    "moving parts."
                ),

                "purpose": (
                    "Motors provide the movement needed for a robot "
                    "to travel, rotate joints or operate mechanical "
                    "mechanisms."
                ),

                "process": (
                    "An electric motor uses electromagnetic forces "
                    "to produce rotation. Its controller can regulate "
                    "its operation through an appropriate motor driver."
                ),

                "classification": (
                    "Common robot motor types include DC motors, "
                    "geared DC motors, servo motors and stepper motors."
                ),

                "example": (
                    "A mobile robot can use two geared DC motors "
                    "to drive its wheels and move forward or turn."
                ),

                "comparison": (
                    "DC motors provide continuous rotation, servo motors "
                    "offer controlled positioning, and stepper motors "
                    "move in controlled steps."
                ),

                "follow_up": (
                    "We can investigate motor drivers, torque, speed, "
                    "power requirements and motion control."
                )
            },

            "controller": {

                "function": (
                    "A robot controller processes information from "
                    "sensors, executes programmed instructions and "
                    "sends commands to actuators and motors."
                ),

                "purpose": (
                    "Controllers coordinate a robot's components. "
                    "They allow sensors, decision-making software and "
                    "actuators to work together to perform tasks."
                ),

                "process": (
                    "A controller receives input from sensors, "
                    "processes the information using programmed logic "
                    "and produces output signals. These signals can "
                    "control motor drivers, actuators and other devices."
                ),

                "classification": (
                    "Robotics controllers include microcontroller-based "
                    "systems, microprocessor-based systems, programmable "
                    "logic controllers and embedded computer systems."
                ),

                "example": (
                    "An Arduino-based robot can receive distance "
                    "measurements from an ultrasonic sensor, process "
                    "the readings and command a motor driver to stop "
                    "the robot when an obstacle is detected."
                ),

                "comparison": (
                    "A controller processes information and makes "
                    "control decisions. A motor driver supplies the "
                    "electrical power needed to operate a motor. "
                    "They perform different but complementary jobs."
                ),

                "follow_up": (
                    "We can explore microcontrollers, processors, "
                    "control algorithms, input/output pins and "
                    "communication interfaces."
                )
            },

            "microcontroller": {

                "function": (
                    "A microcontroller is a compact integrated circuit "
                    "containing a processor, memory and input/output "
                    "peripherals. It executes programmed instructions "
                    "to control electronic devices."
                ),

                "purpose": (
                    "Microcontrollers provide a compact and relatively "
                    "low-cost way to control embedded systems. They are "
                    "commonly used in robots, appliances, sensors and "
                    "automation equipment."
                ),

                "process": (
                    "A microcontroller executes instructions stored in "
                    "its memory. It reads inputs through its peripherals, "
                    "processes the information and controls outputs such "
                    "as motors, LEDs and communication devices."
                ),

                "classification": (
                    "Microcontrollers are available in different "
                    "architectures and families, including AVR, PIC, "
                    "ARM-based microcontrollers and ESP32 devices. "
                    "They differ in processing capability, memory, "
                    "peripherals and communication features."
                ),

                "example": (
                    "The Arduino Uno uses an ATmega328P microcontroller. "
                    "A program can read a sensor connected to its input "
                    "pins and control an output based on the reading."
                ),

                "comparison": (
                    "A microcontroller combines a processor, memory "
                    "and peripherals in one integrated circuit. "
                    "A general-purpose microprocessor typically relies "
                    "on additional external components. A Raspberry Pi "
                    "is a single-board computer, not a microcontroller."
                ),

                "follow_up": (
                    "We can explore CPU architecture, RAM, flash memory, "
                    "GPIO pins, timers, ADC, PWM and communication "
                    "protocols such as UART, SPI and I2C."
                )
            }
        }

        self.components.update({

            "ultrasonic_sensor": {
                "function": "An ultrasonic sensor measures distance by using high-frequency sound waves.",
                "purpose": "It helps a robot detect obstacles and estimate how far away objects are.",
                "process": "The sensor emits an ultrasonic pulse and listens for its echo. It estimates distance from the time taken for the echo to return, using the speed of sound.",
                "classification": "Ultrasonic sensors are active, non-contact distance sensors.",
                "example": "An HC-SR04 can help a mobile robot detect an obstacle ahead.",
                "comparison": "Ultrasonic sensors use sound waves, while infrared distance sensors use light.",
                "follow_up": "We can explore echo timing, measurement range, accuracy and HC-SR04 interfacing."
            },

            "infrared_sensor": {
                "function": "An infrared sensor detects infrared radiation or uses reflected infrared light to detect nearby objects.",
                "purpose": "It helps robots detect objects, obstacles, remote-control signals and heat patterns.",
                "process": "An active infrared sensor emits infrared light and detects reflected light. A passive infrared sensor detects changes in infrared radiation from its surroundings.",
                "classification": "Common types include active IR sensors, passive infrared sensors and infrared temperature sensors.",
                "example": "An IR obstacle sensor can detect an object near a robot using reflected infrared light.",
                "comparison": "Active IR sensors emit light, while passive IR sensors detect existing infrared radiation.",
                "follow_up": "We can explore IR transmitters, receivers, photodiodes and signal processing."
            },

            "encoder": {
                "function": "An encoder converts movement or position into electrical signals that a controller can interpret.",
                "purpose": "It allows robots to measure wheel rotation, motor position, speed and movement.",
                "process": "An incremental encoder produces pulses as a shaft rotates. A controller counts the pulses to estimate movement and calculates speed from their frequency.",
                "classification": "Common types include incremental and absolute encoders, as well as rotary and linear encoders.",
                "example": "Wheel encoders help a mobile robot estimate how far each wheel has travelled.",
                "comparison": "An incremental encoder measures changes in position, while an absolute encoder provides a distinct position value.",
                "follow_up": "We can explore pulse counting, quadrature signals, resolution and speed measurement."
            },

            "dc_motor": {
                "function": "A DC motor converts direct-current electrical energy into rotational mechanical energy.",
                "purpose": "It provides continuous rotation for robot wheels, fans and mechanical systems.",
                "process": "Current flowing through the motor windings interacts with a magnetic field to produce torque. Changing the applied voltage affects speed, while reversing polarity can reverse rotation in suitable DC motors.",
                "classification": "Common types include brushed DC motors, brushless DC motors and geared DC motors.",
                "example": "A geared DC motor can drive one wheel of a mobile robot.",
                "comparison": "A DC motor generally rotates continuously, while a servo motor provides controlled angular positioning.",
                "follow_up": "We can explore torque, speed, motor drivers, PWM and back EMF."
            },

            "servo_motor": {
                "function": "A servo motor provides controlled movement using a motor and a feedback or control system.",
                "purpose": "It allows robots to position joints, steering mechanisms and other moving parts accurately.",
                "process": "A typical hobby servo receives a control signal and uses an internal control circuit to move its shaft towards the requested position.",
                "classification": "Servo systems include positional, continuous-rotation and industrial servo motors.",
                "example": "A small servo can rotate a robot's sensor mount to scan different directions.",
                "comparison": "A positional servo controls an angle, while a typical DC motor is designed for continuous rotation.",
                "follow_up": "We can explore servo signals, PWM, torque, feedback and position control."
            },

            "stepper_motor": {
                "function": "A stepper motor converts electrical pulses into controlled increments of rotation.",
                "purpose": "It is useful when a machine needs controlled positioning or repeatable movement.",
                "process": "A driver energizes the motor windings in a sequence. Each sequence advances the rotor by a step, and the controller can regulate movement by controlling the pulses.",
                "classification": "Common types include permanent-magnet, variable-reluctance and hybrid stepper motors.",
                "example": "A stepper motor can position a robotic mechanism or move an axis in a small CNC machine.",
                "comparison": "A stepper motor moves in steps, while a typical DC motor rotates continuously.",
                "follow_up": "We can explore step angle, drivers, microstepping and torque."
            }

        })


    def get_extended_answer(self, component, question_type):

        extended_knowledge = {
            "ultrasonic_sensor": {
                "advantages": "Ultrasonic sensors can measure distance without physical contact and are generally less affected by object colour or lighting.",
                "disadvantages": "They can struggle with soft, angled or sound-absorbing surfaces, and nearby objects may fall within a blind zone.",
                "limitations": "Their measurements depend on sound propagation, environmental conditions, target shape and sensor range.",
                "applications": "They are used in robot obstacle detection, parking assistance, distance measurement and object detection.",
                "accuracy": "Accuracy depends on sensor specifications, target surface, distance, temperature and measurement conditions."
            },
            "infrared_sensor": {
                "advantages": "Infrared sensors can be compact, inexpensive and useful for nearby object detection.",
                "disadvantages": "Their performance can be affected by sunlight, surface reflectivity, distance and environmental conditions.",
                "limitations": "They have limited range in many applications and can produce unreliable readings when reflected signals are weak or disturbed.",
                "applications": "They are used in obstacle detection, line-following robots, remote controls and temperature sensing.",
                "accuracy": "Accuracy depends on the infrared sensor type, target reflectivity, ambient infrared light and distance."
            },
            "encoder": {
                "advantages": "Encoders provide useful movement feedback and allow controllers to estimate rotational position and speed.",
                "disadvantages": "Incremental encoders require pulse counting and can lose position information if pulses are missed or power is interrupted.",
                "limitations": "Measurement accuracy depends on resolution, signal quality, mechanical alignment and the control system.",
                "applications": "They are used in robot wheels, motor feedback, CNC machines, robotics joints and industrial automation.",
                "accuracy": "Accuracy depends on encoder resolution, signal quality, mechanical alignment and whether movement pulses are missed."
            },
            "dc_motor": {
                "advantages": "DC motors are widely available, relatively simple to control and suitable for continuous rotational movement.",
                "disadvantages": "Brushed DC motors experience brush wear and may require maintenance. Speed and position control may need additional electronics and feedback.",
                "limitations": "Their performance is constrained by available voltage, current, torque, heat and mechanical loading.",
                "applications": "They are used in mobile robots, fans, pumps, conveyors and other mechanical systems.",
                "accuracy": "A DC motor has no inherent position accuracy. Precise positioning requires suitable feedback sensors and a control system."
            },
            "servo_motor": {
                "advantages": "Servo systems provide controlled positioning and can offer accurate movement when properly configured.",
                "disadvantages": "They can cost more than basic DC motors and have limits on torque, speed and operating range.",
                "limitations": "Position accuracy depends on feedback, control quality, mechanical loading and the servo's specifications.",
                "applications": "They are used in robotic joints, steering systems, robotic arms and positioning mechanisms.",
                "accuracy": "Position accuracy depends on feedback quality, mechanical loading, control resolution and the servo specifications."
            },
            "stepper_motor": {
                "advantages": "Stepper motors provide controlled incremental movement and can be positioned without an encoder in suitable open-loop applications.",
                "disadvantages": "They can lose steps under excessive load and may become inefficient or hot during operation.",
                "limitations": "Their torque generally decreases as speed increases, and reliable positioning depends on correct load and driver selection.",
                "applications": "They are used in 3D printers, CNC machines, positioning stages and robotic mechanisms.",
                "accuracy": "Position accuracy depends on step angle, mechanical load, driver settings and whether the motor misses steps."
            },
            "microcontroller": {
                "advantages": "Microcontrollers are compact, relatively inexpensive and combine processing, memory and peripherals in one chip.",
                "disadvantages": "They generally have fewer computing resources than full computers and may have limited memory and processing capacity.",
                "limitations": "Their capabilities depend on processor speed, available memory, peripheral features and power requirements.",
                "applications": "They are used in embedded systems, robots, appliances, sensor interfaces and automation equipment.",
                "accuracy": "Measurement accuracy depends on ADC resolution, reference voltage, sensor quality and calibration."
            }
        }

        component_data = extended_knowledge.get(component, {})
        return component_data.get(question_type)

    def get_component(self, component):

        return self.components.get(component)

    def get_answer(self, component, question_type):

        component_data = self.get_component(component)

        if component_data is None:
            return None

        return component_data.get(question_type)
