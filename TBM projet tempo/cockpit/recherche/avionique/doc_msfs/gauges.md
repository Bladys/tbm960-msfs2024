# Gauges<no value>
All aircraft will have different and varied gauges, but most of the time they can be modeled using the same general process. The main things to note when creating a gauge are:

-   Use a texture set for gauges so they can be reused easily across different aircraft and liveries.

-   Place all details on the texture and not on mesh decals.

-   The values and the colors markers for the gauge are extremely important and should be done from correct and accurate [Visual References](../../../../../samples-tutorials/tutorials/aircraft-checklist/preparation/#visual_refs). Note that sometimes a marker will be on the gauge itself, and it will be on the glass above the gauge, so pay attention to this detail too.


When creating the gauge object you should ensure that the needle is *always* a separate mesh, as it will be getting it's own animation and Babylon animation group. When creating the animation, a good idea is to put a frame at each of the main values of the gauge so that it will match positions precisely with the code that governs how it works.

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/cockpit/gauges/gauge_1_frames.png"
    alt="Frame Distribution Example" >}}


Also note that you should avoid animations going directly to 180° - this could cause the needle to turn the wrong way - or 360° - in which case it may not move at all. So also think about using 90° or 120° rotation angles. Below you can see examples of different gauges and how they are all animated together:

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/cockpit/gauges/gauge_5_animation.gif"
    alt="Various Animated Gauges" >}}


### Containers

A container is basically a scene which contains a number of meshes, their accompanying animations, as well as the animations groups and the LODs that they require too. These are all independent within the project file and are *not* part of an aircraft, which makes them really helpful when you want to use the same gauge(s) in multiple aircraft. Using containers has the added benefit of permitting you to modify or fix something within the gauge in the container file, and then easily have all the aircraft that use the gauge update from that one fix (you just have to open the others aircraft files, then update the container and re-export it without touching anything else).

In the scene the container will look like this (when it's been opened):

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/cockpit/gauges/gauge_2_container.png"
    alt="A Container When Opened In A Scene" >}}

1.  A layer for all the containers

2.  The imported container(s)

3.  A dummy helper where all the animations groups are stored

4.  Various meshes and dummy helpers that may be required


For more information on containers, please see the following page:

-   [Containers](../../../../plugins/3ds-max-plugin/containers/)


### Glass Covers

Most gauges will have a glass covering. The material for this is explained on the page covering [Translucent Elements](../textures/translucent-elements/). For the geometry, you can have a simple plane or a circle with some additional vertices to add more volume to it in order to achieve a nice effect. When not using containers, we would usually merge all these objects together to have just one mesh for all the glass, and so reduce the draw calls in the simulation.

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/cockpit/gauges/gauge_3_glass.png"
    alt="Example Of A Gauge Glass Cover" >}}


### Lights

Lighting for the different gauges will often use a combination of "physical" lights and emissive materials (this is covered on the page about [Cockpit And Cabin Lights](../cockpit-and-cabin-lights/)). For these physical lights, you can place all of them as helpers in your art program (the image below is from 3DS Max), ensuring that they are placed a little bit away from the gauges or other instruments:

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/cockpit/gauges/gauge_4_lights.png"
    alt="Example Of Physical Lights In 3DS Max" >}}


You can then place them into a separate layer which you would tick in the Babylon multi-exporter.