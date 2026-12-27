# Exterior Lights<no value>
When adding lights to the aircraft model we use **emissive meshes**. as the basis for the light output and for Microsoft Flight Simulator 2024 the recommendation is to model lights with a high degree of fidelity, so the model should include not only the covering glass (if appropriate), but the LEDs or filaments that are underneath. In the following example you can see the navigation and strobe lights as modeled on the DA62, without the glass cover, clearly showing the individual LEDs:

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_1.png"
    alt="An Example Of Detailed Light Meshes" >}}


Note that many real aircraft lights are actually white and the colour they emit is created by the glass they are covered with. This is also a perfectly valid way to set up lights in your own models, as illustrated in the image below. Here the the emissive mesh for each LED is white, but the glass covering the LED's has been tinted red and green:

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_3.png"
    alt="Example Of Tinted Glass Covering A Light" >}}


Note that these lights should *always* use the **MSFS 2024 lights** that comes with the SDK plugins for *Blender* or *3DS Max*, and - if you are using the *advanced* light type - this should have the **Channel** option set to "exterior". You can find more information on these lights on the following page:

- [Plugin Light Tools](../../../../plugins/light-tools/)


When it comes to the exporting of the model, the emissive meshes should be distinctly named and on a separate layer so that they can be exported correctly then used in the simulation. For example, if you have a wing light with two emissive meshes they would be called `LIGHT_NavigationRed` and `LIGHT_StrobeLeft`. They would be separated with a centered pivot and then have a Reset Xform applied to them before being exported.

It should be noted that in previous version of the simulation you would have needed to place *helpers* to ensure the light emitters were correctly placed when the aircraft was in the simulation, as these helpers would be referenced in the light definition. However, in Microsoft Flight Simulator 2024 this is no longer a requirement, and light emitters are actually placed in the simulation using [The Edition Gizmo](../../../../../devmode/the-edition-gizmo/) in [The SimObject Editor](../../../../../devmode/editors/simobject-editor/the-simobject-editor/). The exception to this is when the light is on a part of the plane that is *animated*. For example, if the light is on the rudder of the aircraft then you would need to set a dummy to be attached to the animated part (by making it child of it in the hierarchy), then name it appropriately, and then ensure that it is on the "Lights" layer for export. Finally you would need to mention the name of your helper in the `Node` section for the `lightdef.N` definition.

For information related to the setup of lights within the simulation, please see here:

-   [Implementing Lights](../../../../../content-configuration/cfg-files/system/implementing-lights/)


### Light Materials And Textures

Aircraft lights should be created as part of the airframe mesh and require the use a specific material to make them light up in the simulation following the guidelines given below.


#### Basic Setup

For the lights on your aircraft you will normally create a new material and call it "Lights". This is the material name that was obligatory in Microsoft Flight Simulator 2020, but is now optional in Microsoft Flight Simulator 2024. If used, the simualtion will automatically interpret all meshes with this material as emissive, however you also have freedom to associate a *different* material (and the accompanying mesh) using the [`lightdef.N`](../../../../../content-configuration/cfg-files/systems.cfg/#lightdef.N) [`EmMesh`](../../../../../content-configuration/cfg-files/systems.cfg/#EmMesh) and [`EmMeshMaterialName`](../../../../../content-configuration/cfg-files/systems.cfg/#EmMeshMaterialName) parameters to select the mesh and material.

Regardless of the material name, the material *must* be a [Standard](../../../../textures/materials/flightsim-materials/#standard) material, and can use the albedo ([Base Color](../../../../textures/materials/flightsim-material-textures/#base-color-albedo)), [Occlusion(R) Roughness(G) Metallic(B)](../../../../textures/materials/flightsim-material-textures/#occlusionr-roughnessg-metallicb), and [Normal](../../../../textures/materials/flightsim-material-textures/#normal) textures. Additionally, can supply an [Emissive](../../../../textures/materials/flightsim-material-textures/#emissive) texture if required, which we'll discuss further down this page. The material itself should be set up as follows:


{{< tabs/container "Blender" "3DS Max" >}}

{{< tabs/content >}}

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_4_material_blender.png"
    alt="The Lighting Material Basic Setup" >}}

{{< /tabs/content >}}

{{< tabs/content >}}

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_4_material_max.png"
    alt="The Lighting Material Basic Setup" >}}

{{< /tabs/content >}}

{{< /tabs/container >}}

-   Create a new **FlightSim** material and call it "Lights" (or whatever is required, assuming you will set up the lightdef correctly)

-   Set the **Material Type** to *Standard*.

-   Set the **Albedo Colour**, the **Emissive Colour** and the **Emissive Scale / Multiplier**.

-   Set the **Alpha Mode** to *Opaque*.


This is the most basic setup that you can have for the light material, with the most important part to pay attention to being the **Albedo** **Colour**. When *no* emissive texture is supplied, this colour swatch defines the RGB of the emissive colour, with the strength being defined by the "value" of the colour using the HSV palette, for example:

{{< tabs/container "Blender" "3DS Max" >}}

{{< tabs/content >}}

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_5_colour_blender.png"
    alt="Setting The Emissive Colour And Value" >}}

{{< /tabs/content >}}

{{< tabs/content >}}

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_5_colour_max.png"
    alt="Setting The Emissive Colour And Value" >}}

{{< /tabs/content >}}

{{< /tabs/container >}}


In this way you can pick the colour that you want for the light using the *RGB* values, and then adjust its brightness using the HSV*Value* parameter. The approximate brightness for the value is shown in the image below:

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_6_emissive_vals.png"
    alt="Emissive Values Example" >}}


This is obviously not very bright for an emissive material and so you can augment this value using the **Emissive Scale / Multiplier** , which will increase the *brightness* and also the *bloom* from the emissive mesh (for more information on bloom see the [Notes On Bloom](#notes-on-bloom) section). In previous versions of the SDK this value was a simple multiplier from 0 to 100, however for Microsoft Flight Simulator 2024 this has now become an actual emission value in {{< glossterm >}}candela{{< /glossterm >}} per meter², based on the correct mathematical principles that underlie luminosity.

To better help you get the correct values for your lights, here are some real world examples of values that can be used for the emissive multiplier:

-   **Strobe Lights**: The red/white anti-collision strobe lights on the aircraft should be a minimum of 400 {{< glossterm >}}candela{{< /glossterm >}}.

-   **Landing Lights**: These are usually exceptionally bright and one of the most used bulbs in aviation for landing lights outputs around 765,000 {{< glossterm >}}candela{{< /glossterm >}}

-   **Taxi Lights**: A common bulb used for taxi lights will have an output of about 90,000 {{< glossterm >}}candela{{< /glossterm >}}.


As a final note, when setting up your materials you should only have *one material per light type* (emission value), and - in **3DS Max** - the different materials can all be part of a multi-material. In Blender it is possible to approximate how your emissive elements will look, something which is explained in the following section: [Emissive Previews In Blender](#emissive-previews-in-blender)


#### Using An Emissive Map

Instead of using the emissive **Value** and **Multiplier** values to generate the emissive, you can supply an **Emissive Map** as the [Emissive](../../../../textures/materials/flightsim-material-textures/#emissive) texture of the material. It's important to note that the emissive value *will have no effect* when you supply an emissive texture, but the emissive multiplier will. This leads to the following situation:

-   The light colour when the light is *off* will be defined by the albedo ([Base Color](../../../../textures/materials/flightsim-material-textures/#base-color-albedo)) texture. Note that the UV mapping should not overlap for the lights which have different colors.

-   The emissive colour when the light is *on* is defined by the **Base Colour** setting.

-   The emissive value setting will not be used to set the emissive brightness, instead that will be set by the **Emissive Map**. When creating the emissive map, all the emissive elements should be 100% white on the texture, and the elements that aren't emissive should be black.

-   The **Emissive Multiplier** value will modify the brightness.


#### Notes On Bloom

The bloom effect appears in the simulation when there is an emissive value strong enough to generate it. This effect is not directly controllable but can be modified by changing the emissive value or the emissive multiplier value. The following things are worth noting about this effect:

-   Bloom appears only when a pixel of an emissive zone is visible by the player. However, as there are no *real* photons being emitted, it is possible that the bloom effect will disappear when viewed by the user at a tight angle, even though the emissive emissive zone (like a bulb) can be seen.

-   Bloom is linked to the emissive value intensity and the size of the emissive zone, such that:

    -   a stronger value - especially in the Emissive Multiplier - will generate more bloom.

    -   a larger emissive zone will generate more bloom.

-   Bloom can also be reduced and affected by some external parameters:

    -   a glass material with an albedo map will reduce the bloom effect, and more dark colours in the albedo map means more reduction in bloom.

    -   the windshield material will also reduce the visible bloom effect from lights by a small amount.

-   Bloom quality is affected when we look at it through a glass material (whatever its parameters), however this quality reduction is only really visible when the emissive source is viewed up close.


#### Emissive Previews In Blender

In Blender it is possible to visualise the emissive and bloom effects, however it requires some adjustments to the viewport depending on the time of day you want to reproduce from Microsoft Flight Simulator 2024. The best approach is to pick a specific time of day in-simulation, then open Blender side by side and adjust the viewport until your emissive elements looks as close as possible to those you see in the simulation.

{{< callout context="note" title="NOTE" icon="outline/bulb" >}}

This process will **not** give you a perfect one-to-one match, but it should be close enough for you to set the emissive material properties accurately.

{{< /callout >}}

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_12_blender_emissive_example.png"
    alt="Example Showing The Blender Viewport Side-by-Side With The Simulation" >}}


##### Daytime Setup

To approximate the look of daytime in the simulation, you will need to do the following

-   Set the environment lighting strength to 1

-   Change the View Transform to Filmic (this makes the bloom effect look closer to the version in the simulation)

-   Enable compositing nodes in the viewport, add a Glare node, and set it to Bloom.

-   Adjust the bloom threshold by comparing with the in-game render (in the example image, below, a threshold of 45 has been used).

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_13_blender_emissive_day.png"
    alt="Example Showing Approximate Emissive Daytime Setup" >}}


##### Nighttime Setup

The nighttime setup is almost identical to the daytime setup, but with these specific changes:

-   Set the environment lighting strength to a very low value, or directly to 0.

-   Set the bloom threshold to 0

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_14_blender_emissive_night.png"
    alt="Example Showing Approximate Emissive Nightime Setup" >}}


### Sky Portals

Sky portals are a kind of light that is applied to the exterior of *all* windows that show any interior and that simulate additional sunlight in a way which gives improved visual fidelity to the characters within the aircraft. To add these kinds of light sources, you will first need to add a **Sky Portal** light in your modelling software (this will have been added to your tools when you installed the SDK [Plugins](../../../../plugins/plugins/)).

{{< tabs/container "Blender" "3DS Max" >}}

{{< tabs/content >}}

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_7_skyportal_create.png"
    alt="Adding A Sky Portal Light In 3DS Max" >}}

{{< /tabs/content >}}

{{< tabs/content >}}

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_7_skyportal_create_blender.png"
    alt="Adding A Sky Portal Light In Blender" >}}

{{< /tabs/content >}}

{{< /tabs/container >}}


When added to the scene the Sky Portal light will be shown with two concentric circles, and it's the **inner** circle that is the actual portal, and any windows the light is placed over should encompass this circle completely, and the "dome" (3DS Max) or "direction" (Blender) should be pointing *inside* the aircraft. The inner circle is defined using the **inner angle** parameter for the light in 3DS Max / Blender, and thew **outer angle** should always be set to 180.

The image below shows the right and wrong way to set this up in your modeling software:

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_8_skyportal_place.png"
    alt="The Correct And Incorrect Way To Set Up Sky Portals" >}}


You should ensure that each portal is included on a sub-layer of the element that will be getting exported, for example, if you are adding portals to the fuselage, then these would be on a sub-layer of the x0 LOD for the fuselage, so they are all exported along with that part of the aircraft. The image below shows the fuselage setup for an airliner where passengers will be added later, and so each window requires a Sky Portal:

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_9_skyportal_example.png"
    alt="Fuselage Example Showing SkyPortal Setup" >}}


#### Setting Ambient Occlusion Values

Adding the Sky Portals to the model is not enough to ensure that the lighting is correct on the interior character models, and once the model is finished and exported, you will also need to "tweak" the **ambient occlusion** settings for the nodes where the passengers, copilot and pilot will be seated. This is done using the `node_occlusion_factor` parameter from the [navigation_graph.cfg](../../../../../content-configuration/cfg-files/navigation_graph.cfg/):

{{< image-center
    src="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_10_skyportal_nodes.png"
    alt="Example AO Settings For Nodes Where Passengers Sit" >}}


Character AO should be similar, or even a little darker, to the interior scene. The image below shows the difference that the combination of a Sky Portal with good AO settings can make to a scene. It's subtle, but greatly improves the immersion of the visuals (mouse over the image to see the effect):

{{< image-hover
    src="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_11_skyportal_example_1.png" 
    hover="images/3_Models_And_Textures/Aircraft/airframe/lights/lights_11_skyportal_example_2.png" 
    alt="Example Of The Difference Using A SkyPortal Makes To interior Lighting" >}}


It should be noted that, as with any other type of light, Sky Portals can be debugged in the simulation using the [Lights](../../../../../devmode/editors/simobject-editor/debug/simobject-debug-menu/#lights) option in the [SimObject Debug Menu](../../../../../devmode/editors/simobject-editor/debug/simobject-debug-menu/).
