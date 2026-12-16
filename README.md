# Ledipeli – Final report

**PRODUCT DESIGN AND IMPLEMENTATION**

Ledipeli – Games and software using Computer vision hand tracker and LED matrix display

Ilmari Patrikainen, Joni Mäyrä, Valtteri Ahava

Final report
Spring 2026
Information and Communication Technology
Oulu University of Applied Sciences

# ABSTRACT

Oulu University of Applied Sciences
Degree Program in Information and Communication Technology
Option of Embedded systems

Author(s): Ilmari Patrikainen, Joni Mäyrä, Valtteri Ahava
Title of thesis: Ledipeli
Term and year of completion: spring 2026
Number of pages: 21 + 2 appendices

Aim of the project was to design and produce a device with led matrix as a display and hand tracking as controls for games. Camera would capture users hand movements and gestures using computer vision model and transfer those to input for the game. Games have individualized Web interfaces with statistics and controls for each game. Raspberry Pi 5 is used to run everything. Only the visualization is left for external device such as laptop, even though the WEB GUI is hosted by the Raspberry Pi itself.

# SUMMARY

Oulu University of Applied Sciences
Degree Programme in Information Technology
Embedded Software Development

Authors: Ilmari Patrikainen, Joni Mäyrä, Valtteri Ahava
Title of the work: Ledipeli
Semester and year of completion: spring 2026
Number of pages: 21 + 2 appendices

The project designed and implemented a software-driven device that lets the user play self-made games using only hand movements and gestures. The display is a self-designed 48x48 LED matrix display built from 36 ready-made 8x8 LED matrices, powered by three 60 W 5 VDC 12 A power supplies. Hand movements and gestures are tracked with the Google MediaPipe Gesture Recognizer computer vision model. A Raspberry Pi 5 computer was used to run the display and the computer vision model; it runs an operating system image built with the Yocto Project. Additional information that did not fit on the display is sent to a web site through a Mosquitto MQTT broker.

# GLOSSARY

| Term | Meaning |
|---|---|
| BitBake | Build tool used by the Yocto Project to manage the build process of a Linux operating system. |
| BSP | Board support package. A software layer that initializes the hardware. |
| GPIO | (General Purpose Input/Output) A general digital interface that can be used, for example, to read an external button. |
| HIL | (Hardware-In-the-Loop) A testing method in which real hardware is tested with the help of a simulation. |
| MQTT | (Message Queuing Telemetry Transport) A messaging protocol used for data transfer between programs through a message broker. |
| SPI | (Serial Peripheral Interface) A synchronous serial communication bus for data transfer. |
| Yocto Project | An open-source development environment for building customized Linux operating systems. |

# INTRODUCTION

The goal of the project was to design and build an interactive game device in which games are controlled with hand movements and gestures instead of traditional controllers. The display of the device is a self-built 48 × 48 pixel RGB LED matrix, and the user's movements are tracked with a camera and a computer vision model. The project combined embedded software development, electronics, computer vision and networking technologies into one working whole.

The starting point of the project was to build a sufficiently extensive whole in which the group members could apply previously learned skills and get to know new technologies. In particular, the goal was to become familiar with building a custom Linux operating system with the Yocto Project development environment, controlling hardware with Linux kernel drivers, and implementing real-time hand tracking using computer vision.

During the project the hardware, software and user interface of the device were designed and implemented. The result is a self-starting game device that recognizes the user's hand movements, runs games and shows their graphics on the LED matrix.

![Figure 3. The final product](figures/fig3.png)

*Figure 3. The final product*

# 1 PROJECT IMPLEMENTATION

For the implementation of the project we received only short instructions and a few requirements. In other words, the implementation was largely up to the group to decide. In this chapter we describe the methods, software, important documents and the architecture used in the project.

## 1.1 Choosing the topic

According to the assignment in the Moodle course area, the criteria for choosing the topic were the following: the scope of the topic must be sufficient for a 15-credit project, and the project may produce a physical device or a system consisting of software and/or hardware.

By a joint decision of the group, we set out to make a challenging device that would test the group's skills. The aim was to learn new skills that would also be useful when looking for work.

## 1.2 System architecture

This section describes the different internal processes of the Raspberry Pi 5 and how they communicate with each other.

### 1.2.1 Overall architecture and layer structure

The overall architecture of the project extends over a wide range of areas of information technology. The overall architecture includes parts that operate in user space, in kernel space, on the hardware and in the local network.

In user space the main programs communicate with each other using sockets, and they send and receive hardware data from kernel space through /dev/ hardware interfaces. Nginx maintains the web user interface and forwards the data of the Mosquitto broker to the web user interface on the user's computer using the WebSocket protocol.

![Figure 1. Overall architecture of the hardware.](figures/fig1.png)

*Figure 1. Overall architecture of the hardware.*

The system architecture can also be divided into a layer structure that separates user space, kernel space, hardware and the local network from each other. In this way each layer has its own area of responsibility.
* **Layer 1. User space**
    * The project's own programs, managed by systemd.
    * Game-engine runs the games
    * Hand-tracker runs the MediaPipe hand recognition
    * Nginx web user interface and the Mosquitto MQTT broker
* **Layer 2. Kernel space**
    * Custom LED matrix hardware interface (/dev/ledmatrix)
    * Linux Ethernet and USB drivers
* **Layer 3. Hardware**
    * USB camera
    * LED matrix
    * Raspberry Pi 5
* **Layer 4. Network**
    * Ethernet network 10.42.0.0/24, in which the Raspberry Pi is at address 10.42.0.2.
    * React web user interface

![Figure 2. Layer diagram](figures/fig2.png)

*Figure 2. Layer diagram*

### 1.2.2 Data flow and interfaces

The project used an MQTT broker and a Unix socket for data transfer. The Unix socket was used only for the hand tracking data flow. Mosquitto was used as the MQTT broker. The whole backend on the game engine side uses port 1883, that is, the TCP protocol, for transmission. The frontend, on the other hand, used port 9001, that is, the WebSockets protocol. The game engine had its own bridge object to the broker, with which it can receive data from subscribed topics and push data to various topics.

![Data flow of the system](figures/dataflow.png)

The nginx server was used on the frontend side. The root folder of the nginx base file index.html is /usr/share/nginx/html, from which the main.jsx file of the Web GUI is fetched. The proxy pass for nginx MQTT was set to "mqtt_websocket_backend" 127.0.0.1:9001. The proxy pass makes nginx act as a relay server for MQTT traffic. The jsx and css files of the Web GUI were built with npm 10.9.9 and nodejs 22.23.3. The network file of the Raspberry Pi used the name eth0, the address 10.42.0.2/24 and the gateway 10.42.0.1.

### 1.2.3 Power distribution and signal architecture

Because the limited brightness of the display LEDs is 15 %, one LED used about 10 mA of current compared with the maximum of 60 mA. The matrix was made of 36 8x8 matrices and each matrix received about 640 mA. The whole matrix used about 23–25 A of current in total. In the project the power of the matrix was divided between six rows, so that each row received about 4 A. In the project the Raspberry Pi 5 can use a maximum of 5 A of current.

## 1.3 Requirements specification

Drawing up the requirements specification was one of the most central tasks of the early phase of the project. The requirements list determines well which components can be used in the system and which cannot. The chosen components, in turn, strongly guide the architecture and implementation of the software side.

Table 1. Requirements specification for the project Ledipeli

| Functional requirements | Description |
|---|---|
| Multi game support | Includes minimum of 2 different games interchangeable via web interface |
| Web GUI | Web GUI displays real-time game status, high scores, and active game selection. |
| Hand controls | Hand gesture recognition processes camera frames at >30fps with minimal latency |

| System requirements | Description |
|---|---|
| Operating system | For educational and optimization purposes we use Yocto linux OS (poky) |
| System power | Powered via a single 230V AC mains input. This feed power to the LEDs and Raspberry Pi via converter |

| Performance requirements | Description |
|---|---|
| Camera | At least 30fps. Wide enough FOV |
| 24x24 LED-matrix screen | The matrix display works with 12V WS2815 addressable LEDs |
| Latency | The latency between hand gesture and function in game must not be too big |

## 1.4 Hardware and electronics

This section goes through all the electronic devices used in the project. Under each heading there is an explanation of why that choice was made. Figure 3 shows the final product.

![Figure 3. The final product](figures/fig3.png)

*Figure 3. The final product*

### 1.4.1 Bluecloud W102 2K web camera

In choosing the camera, the most important requirements were sufficient image quality, frame rate and field of view, because hand movement recognition happens in real time. This model suited the requirements, and one of the group members happened to have it spare.

### 1.4.2 WS2812B LED matrix

A 48x48 LED matrix built from ready-made 8*8 LED matrices was used as the display. Power was distributed from three LPV-100-5 60W 5VDC 12A power supplies to six rows, so that the current was divided evenly across all matrices. WS2812B LEDs use a three-byte (24 bit) address meant for the GRB values of the LED. Additional addresses can be given to the LED, in which case the LED passes the unused addresses on to the next LED in the line.

### 1.4.3 Raspberry Pi 5

We chose the Raspberry Pi 5 to run the software because its computing power was sufficient to run the project's programs at the same time. During development we also tried the Raspberry Pi 3 model, but its performance was not sufficient. Compared with, for example, an ESP32 development board, the Raspberry Pi 5 had the necessary connections (Ethernet, USB) as well as GPIO and SPI connections for the matrix and peripherals. In addition, the Raspberry Pi platform is perfectly suited to a Linux-based implementation, which was essential because we wanted to use the Yocto Project environment in the project.

### 1.4.4 LPV-100-5

The LPV-100-5 is a 60W 5 VDC 12A constant-voltage driver intended for LEDs. With three drivers 36 A of current could be supplied to the LED matrix. This was enough as long as the brightness of the LED matrix was kept low.

### 1.4.5 3D-printed frame

The main structure of the project is a 3D-printed frame that places the LED matrices far enough apart and makes it possible to detach segments and change their order. The matrices are attached to the prints with coated steel wire. The wire turned out to be strong enough, tightenable, unobtrusive and a budget-friendly solution.

### 1.4.6 Samsung Odyssey G7 monitor stand

The project made use of an existing Samsung Odyssey G7 monitor stand as the support structure of the device. With it the LED matrix could be raised to a suitable height, and space was created for the camera and the power unit. When all the components are attached together in one sturdy structure, the project is more convenient to carry around as a single package instead of many separate components.

## 1.5 Firmware and software

The project contains many different internal programs that work together. This section describes how these important internal software parts work.

### 1.5.1 Yocto

For the project we developed a minimal Linux operating system image using the Yocto Project development environment. With the Yocto Project development environment we customized the operating system entirely for the purpose of the project. The resulting image contains the software required for operation, without needing to install them separately on the device after installing the operating system.

Layers in Yocto are collections of directories that define which settings and programs the built image contains. The BitBake recipes of the layers define the installation locations of files and programs and the properties of the images.

We configured the Yocto and BitBake environment using the local.conf configuration file. We chose the Raspberry Pi 5 board-level software package, from which we removed unnecessary features, such as Wi-Fi and Bluetooth support and the graphical user interface (X11, Wayland, OpenGL and Vulkan). In this way the image stayed minimal and contained only the dependencies required by the software.

The device's boot manager is the systemd boot manager, which starts running the programs when the device is started, without separate actions.

We selected the layers used by BitBake by editing the bblayers.conf file and added all the layers used in the project to the image:

| Meta layer name | Purpose |
|---|---|
| Meta | Yocto's core classes, machines and BitBake base configuration |
| Meta-poky | Poky distribution settings |
| Meta-yocto-bsp | The Yocto Project's official BSP support |
| meta-raspberrypi | BSP, kernel and boot files for Raspberry Pi machines |
| meta-openembedded/meta-oe | General OpenEmbedded recipes and tools |
| meta-openembedded/meta-python | Python-based applications and libraries |
| meta-openembedded/meta-networking | Network programs and services |
| meta-openembedded/meta-webserver | Web servers and their dependencies |
| meta-ledipeli | The project's own image, settings, application and recipes |

Table: Purposes of the Yocto layers in the project

### 1.5.2 Meta-ledipeli

Our project directory and the project's Yocto layer Meta-ledipeli contain all of the project's software files, kernel drivers, script tools, Linux services and BitBake recipes for the images and programs. Its purpose is to add a recipe for the project-specific ledipeli image.

The ledipeli image contains the hand tracking program, the LED matrix drivers, the game engine and the web user interface. The image is built on the Yocto core-image base and all the software required for operation is installed in advance.

![Figure 4. The directory structure of the project's Yocto meta layer, with comments](figures/fig4.png)

*Figure 4. The directory structure of the project's Yocto meta layer, with comments*

### 1.5.3 Kernel driver and Device Tree

The project's LED matrix works with three parallel SPI channels, which feed data in parallel to different segments of the matrix to form the image. The SPI channels are controlled by the ledmatrix kernel driver, which receives complete GRB image frames using the /dev/ledmatrix hardware interface and divides the data between the three SPI channels of the image. The parallel SPI method is used because the LEDs of the matrices have an exact operating frequency and there is a large number of LEDs. If the LEDs were controlled with only one SPI channel, the refresh rate of the matrix display would be limited to only about 15 Hz. Using three SPI channels raises the maximum possible refresh rate to about 43 Hz.

Formulas:

ledcount = 48 · 48 = 2304
bitsPerColor = 24
minResetTimeMs = 0.05
numChannels = 3
bitsPerChannel = (ledcount / numChannels) · bitsPerColor = 18432
transferPerBitMs = 0.00125
dataTransferMs = transferPerBitMs · bitsPerChannel + minResetTimeMs = 23.09
maxHz = 1 / (dataTransferMs · 10-3) ≈ 43.31 Hz

The ledipeli-spi-ws281x.dts Device Tree overlay defines how the control of the LED matrix is connected to the SPI buses of the device. In addition, the overlay tells which GPIO pins the SPI buses use. The kernel driver recognizes the channels based on the device identifier defined in the Device Tree and can then send LED image frames to them. The overlay also disables one general-purpose SPI device.

### 1.5.4 Linux services

The project's Yocto meta layer adds two Linux services essential to the project, which the device needs in order to work correctly. The first of them is Game-engine.service, which starts the game engine program, which in turn manages the device's game software instances. The other essential service is hand-tracker.service, which starts the MediaPipe computer vision inference program and creates a /tmp/hand_tracker.sock Unix socket instance from which the game engine reads the user's hand gestures.

The meta layer also includes other services essential to the operation of the device, such as the nginx server/reverse proxy and the mosquitto MQTT broker, which are used to maintain the web user interface.

### 1.5.5 Game engine

The game engine, that is /bin/game-engine/, is responsible for running the device's games. Its purpose is also to abstract the user input and the LED matrix driver software into a clear and easy-to-use base game object (BaseGame). The game engine also listens to the GPIO buttons and directs their input to the game logic.

| Part | Responsibility |
|---|---|
| Game management | Starting game instances, switching games and passing input to game instances. |
| Shared game base | A superclass object for game instances that shares common properties between games. |
| Individual games | Implement the game-specific logic and the updating of the game state. |
| Inputs | Hand tracking and buttons pass the player's actions to the game or to game management. |
| Control messages | Through MQTT, commands related to, for example, switching games and the game state are received. |
| LED matrix control | The image produced by the game is passed to the LED matrix through a separate software interface and the kernel driver. |

![Figure 5. Abstracted game engine logic](figures/fig5.png)

*Figure 5. Abstracted game engine logic*

**Example of how the game engine works: the Space Invaders game**

When the game engine starts, it loads the first game from the configuration file, which is Space Invaders. The game management of the game engine (gamemanager.py) calls the constructor of the game object, which also calls the constructor of the shared base game (base_game.py). The constructors initialize the shared functions and the game state, after which the game moves into the game logic loop.

The main loop calls the functions in the following order:
* Handle the player's input
* Update the game logic / game state
* Render the game
* Draw the game on the LED matrix

The games are controlled mainly by the position and gestures of the player's hand as interpreted by the camera. In the Space Invaders game on the device, the position of the user's hand on the horizontal axis controls the player in the game. The device also has four buttons, which are used for selecting, starting and pausing games.

### 1.5.6 Hand tracking software

The hand tracking software is our device's primary way of receiving the user's input. It is used in the device's games to control the player character. The hand tracking software uses computer vision techniques such as wrist localization, 21-landmark modelling and interpretation of hand gestures from the data, using Google's MediaPipe Hand Gestures computer vision pipeline.

![Figure 6. The modelling points of the Google MediaPipe Hand Gestures recognition, illustrated](figures/fig6.png)

*Figure 6. The modelling points of the Google MediaPipe Hand Gestures recognition, illustrated*

The hand tracking software Hand-tracker passes data to the game engine using the /tmp/handtracker.sock Unix socket connection, which is created by the hand-client Python library owned by the game engine. The transmitted data contains the hand coordinates, normalized between zero and one, in x, y form, and the recognized gesture.

| ID | Category identifier | Hand gesture |
|---|---|---|
| 0 | Unknown | Not recognized |
| 1 | Closed_Fist | Hand closed into a fist |
| 2 | Open_Palm | Open palm |
| 3 | Pointing_Up | Index finger pointing up |
| 4 | Thumb_Down | Thumb down |
| 5 | Thumb_Up | Thumb up |
| 6 | Victory | Index and middle finger in a V position |

### 1.5.7 Web user interface

The project's web user interface is used for showing the game state, test simulation and testing settings. The web user interface can be reached through a browser by entering the address 10.42.0.2, if the user has connected the computer with an Ethernet cable to the same 10.42.0.0/24 subnet.

![Figure 7. The web user interface of the Space Invaders game at address 10.42.0.2](figures/fig7.png)

*Figure 7. The web user interface of the Space Invaders game at address 10.42.0.2*

The user interface was implemented with the React JavaScript library, because React is a component-based library, with which the views and functions were easy to split into clear, separate components.

The main page of the web user interface, 10.42.0.2, is a page that shows information about the active game on the screen. The main page reads the MQTT values published by the game engine and renders the state information of the active game on the screen. The state information includes the player's lives, score, high score, the active hand gesture, the button functions and the gesture functions.

The web user interface also includes the 10.42.0.2/simulator simulator page, which made it possible to develop games without the matrix or push buttons. The simulator works by rendering the matrix data published by the simulator onto an HTML canvas element and by calling the button functions using the JSON-RPC 2.0 remote procedure call protocol.

![Figure 8. The game view of the WEB GUI for the game Space Invaders](figures/fig8.png)

*Figure 8. The game view of the WEB GUI for the game Space Invaders*

# 2 TESTING

## 2.1 Software testing

During the project continuous testing was carried out, with the aim of verifying the functionality of each component before combining it into the whole. What was essential for the project in testing was the possibility to test the software independently without physical components.

### 2.1.1 Hardware-in-the-Loop (HIL) testing

The project used the Hardware-in-the-Loop (HIL) method, in which a Raspberry Pi 3 acted as the actual hardware for running the software and the physical LED matrix was simulated through the WEB GUI user interface.

Each member of the project group had their own Raspberry Pi 3, on which a lightweight version of the software had been built. Such a testing environment made it possible to develop and test the software on the group members' own devices. In this way the functionality could be examined already in the development phase, before the LED matrix was assembled. In addition, each group member produced one or more games for the project. For this purpose the method proved to be very good.

### 2.1.2 GPIO button simulation

In the actual game device the physical buttons were connected to the GPIO pins of the Raspberry Pi 5. The game engine reads the GPIO pins and calls the necessary functions through them. For each member's own testing environment described in section 2.1.1 to work, the buttons had to be included in the simulator as well.

A JSON-RPC call contains the name of the method to be called and possible parameters. The game engine receives an MQTT message, processes it as a JSON-RPC call and directs execution to the function specified in the call. In button simulation this function is passed to the GameHandler of the game engine, which performs the same function as pressing the physical GPIO button.

## 2.2 Hardware testing

Hardware testing played an important role for the project, because many changes were made to the project as a result of it. Among other things, a few components were replaced once we got to see things in practice instead of theory. Some things worked better than in theory and others worse.

### 2.2.1 Testing the matrix

The matrix was tested, before the project's official power supplies had arrived, with a power supply of about 1.5 A. With this, results were obtained in the early phase, at first with one matrix and finally with one row of six matrices. A lack of power was already starting to show here.

When the power supplies arrived, we tested them one segment at a time before connecting the whole system together. In the tests the segments always got their power so that one segment (6x2) received power from one power supply. As discussed later in section 3.3, this was not sufficient, but at this stage the problem was not noticed with a single matrix segment. Only when we tested all the panels did we notice brightness differences in a few brighter animations, and after that the testing began.

In testing we simply changed the power feed from three points to six points and the problem was solved. More detailed tests were not carried out; we were satisfied with the results obtained.

# 3 OBSERVATIONS AND PROBLEMS

During the implementation of the project various technical challenges were encountered, related to software development, the operation of the hardware and fitting the different components together. During the project observations were made about the operation of the system and problem areas were identified whose solution required investigation and testing. This section deals with the problems observed during the project, their effects on the progress of the work and the solutions used.

## 3.1 Funding

One of the most significant factors in choosing the components was the available budget. The school could have funded components ordered through the Farnell or DigiKey websites. However, not all components suitable for the project could be found from these suppliers.

The perfect solution for the project would have been a long 12 V LED strip with individually controlled LEDs. Such products were found on the previously mentioned sites, but the project would have required so many metres of this product that it would have been difficult to justify to the school's funding.

For this reason we decided to look for alternative components at our own expense. This led to freer component selection, but with a greater effect on personal budgets. The budget was divided among each member of the group, so in reality no one suffered a big loss.

## 3.2 LED matrix

For the reasons presented in section 3.1, 36 WS2812B LED matrices operating at a 5 V operating voltage were chosen for the system, each of which contains 8 × 8 individually controlled RGB LEDs. The pixel density of the chosen matrices was slightly higher than the original target, but in practice this only made the physical size of the whole display more compact. A technical challenge was the choice of a 5 V operating voltage instead of 12 V, because the same electrical power requires a considerably higher current at a lower voltage. This required heavier and more expensive power supplies as well as more careful dimensioning of the power feed and wiring. This was, however, easier to justify as a purchase with the school's funding because of their reuse potential. We decided to order three 12 A power supplies.

This was a compromise solution, because a system of 2 304 LEDs at full power would have theoretically required a current of about 138 A (60 mA/LED) (Worldsemi n.d.), whereas the theoretical combined current of the ordered power supplies was only 36 A. We decided to limit the LED power to 15 %, calculating a potential maximum of about 20–30 A, while leaving a suitable safety margin.

Human vision perceives changes in brightness non-linearly, according to Stevens' power law (Figure 9) (Burgess 2014; Stevens 1957). For this reason we decided to carry out various tests at different brightnesses and found 15 % to be the optimal brightness.

![Figure 9. The effect of gamma correction on perceived brightness (Burgess 2014)](figures/fig9.png)

*Figure 9. The effect of gamma correction on perceived brightness (Burgess 2014)*

## 3.3 Power distribution

In the early phase the power feed of the LED matrix was divided into three different segments. This, however, led to a clear brightness difference, in which the first matrix panels of each segment burned considerably brighter than the panels at the end of the chain, because of the voltage drop caused by the circuit boards and connections.

The problem was solved by changing the power distribution so that the supply voltage was fed to each row of the matrix separately (six supply points in total). This evened out the voltage across the whole matrix, thanks to which all the LEDs now burn at a visibly even brightness.

## 3.4 Hand tracking and gesture recognition

We had to rewrite the hand tracking implementation three times because of different problems.

| Version | Implementation method | Conclusion |
|---|---|---|
| 1.0 | Unofficial MediaPipe meta-layer | Compatibility problem with the Raspberry Pi 3 architecture |
| 2.0 | Customized MediaPipe inference engine using the C++ programming language | The computer vision pipeline did not work. |
| 3.0 | Precompiled MediaPipe library through the Python package manager. | The MediaPipe library worked on the Raspberry Pi 5 architecture |

## 3.5 Raspberry Pi

In the early phase of the project a Raspberry Pi 3 platform was used in software development, but it was soon noticed that its computing power was not sufficient to run all the functions of the system simultaneously and smoothly enough. The lack of computing power was proven by a noise simulation of hand recognition. We simulated only noise for the computer vision, without even any hands in the image. The result of the test on the Raspberry Pi 3 was an average of 5 FPS. We got a Raspberry Pi 5 for the test and ran the same test on it. The result was an average of 24 FPS. This was sufficient justification for the fact that we got that Raspberry Pi 5 on loan from the school.

## 3.6 The Raspberry Pi SPI channel

During development problems were noticed in the functioning of the SPI channel. A couple of times one of the three segments stopped working. That segment gradually turned individual matrices completely white. We tested switching the feed to another segment, but the same problem continued, so the fault was on the Raspberry Pi's end. We moved on to testing the SPI channel with an oscilloscope and noticed that there was clearly something wrong in the channel.

According to one theory the Raspberry Pi's internal pull-down resistor could have been the cause of everything, so we tested adding a corresponding component externally. The solution was correct and the product works as expected. The reason for the failure of the component is not known, so the fault may recur in the future.

![Figure 10. The broken SPI channel did not pull the logical zero down fast enough, which caused the data not to reach the LEDs.](figures/fig10.png)

*Figure 10. The broken SPI channel did not pull the logical zero down fast enough, which caused the data not to reach the LEDs.*

![Figure 11. Zoomed image of the SPI channel fixed with a 50 kΩ pull-down resistor](figures/fig11.png)

*Figure 11. Zoomed image of the SPI channel fixed with a 50 kΩ pull-down resistor*

## 3.7 Beta testing

In the final phase of the project the almost finished device attracted a lot of attention, as a result of which several people have been able to test the device during development. When a person from outside the project tests the device, problems can be seen that would not come up if only a group who knows the device inside out tested it.

Based on user feedback we have sought to improve the final product. Figure 12 shows a person from outside the group testing the game. As a result of the feedback received, we changed, among other things, the hand gesture for rotating the Tetris blocks. The clarity of the UI has also been improved considerably to be more intuitive.

![Figure 12. A beta tester from outside the group](figures/fig12.png)

*Figure 12. A beta tester from outside the group*

# 4 ACHIEVED RESULTS

## 4.1 The final product

The goals of the requirements list drawn up in the early phase of the project were mostly reached already by the middle of the project. The original goal was to implement the power supply of the whole system through a single power cord, but this requirement received less attention as the project progressed and was finally almost completely forgotten. In the final phase of the project it was decided not to implement it because of schedule pressure and technical risks.

In terms of functionality the end result even exceeded the original goals. The requirements list required at least two games switchable through the web user interface (Web GUI), but four games and a wide selection of different animations were made for the finished device. In addition, usability was improved by building a physical GPIO button panel, with which switching and starting games and other basic functions can be done directly from the device in addition to the web user interface.

In hand movement recognition a speed of about 23 FPS was reached, when the original goal was 30 FPS. In practice the difference is hardly noticeable, and there is no delay in the controls that would hinder playing. Very sudden movements sometimes cause challenges for the camera, but with a calmer playing style the device works completely flawlessly.

# 5 THE FUTURE OF THE PRODUCT

## 5.1 Is the product finished?

The joint decision of the group is that the product will not be developed further for the time being before the presentation of the Product Design and Implementation course. For the course, I believe the product is finished enough. However, the aim is to take part in the Demo Day event organized at OAMK. For the event the appearance of the product will be developed to be more professional and some of the games will be improved.

When we examined the project in hindsight, we noticed that we had progressed largely according to the agile software development model (Saigon Technology 2026). The course in practice includes steps 1–4 seen in Figure 13. We are currently at step 4, "release", that is, we will release the product at the final presentation.

![Figure 13. The cycle of agile software development (Saigon Technology 2026).](figures/fig13.png)

*Figure 13. The cycle of agile software development (Saigon Technology 2026).*

## 5.2 Competition

Ledipeli combines a traditional LED-driven display and computer-vision-based hand tracking into one interactive gaming experience. The special features of the product are the brightness of the LEDs and controlling the game by hand.

Over the course of history we have seen various attempts at hand-controlled games such as the Wii, the PlayStation 2 EyeToy and the Xbox Kinect, to mention only a few. Each of these has been a small hit, but they have not gained large support for long and have already been forgotten. Currently the biggest boost is with Virtual Reality glasses and the hand gesture interpretation they bring, although even that has experienced fading popularity. LED matrix displays have also been seen a lot on the market and are in use in many places.

Our product could be best suited to presentation events, where it is shown how the technologies of this device have been made to work as a single whole. The commercial potential of the product is difficult to estimate, but I would believe that as such the product would not succeed well commercially.

# REFERENCES

https://docs.yoctoproject.org/

https://github.com/KOODIJONI/meta-ledipeli

https://en.wikipedia.org/wiki/Nginx

Worldsemi. n.d. WS2812B Intelligent control LED integrated light source. Datasheet. Retrieved 14.12.2026. https://cdn-shop.adafruit.com/datasheets/WS2812B.pdf

Saigon Technology. n.d. Agile Software Development Lifecycle: Phases, Models & Best Practices. Blog post. Retrieved 14.12.2026. https://saigontechnology.com/blog/agile-methodology/

https://www.jsonrpc.org/specification
