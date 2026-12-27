# Adding An EFB<no value>
In Microsoft Flight Simulator 2024, aircraft are now all equipped with an Electronic Flight Pad ({{< glossterm >}}efb{{< /glossterm >}}). This device can either be a custom model or one of the default devices, and it can run "default" apps that are available to all {{< glossterm >}}efb{{< /glossterm >}}'s in the simulation, or it can run custom apps that have been created for use in an {{< glossterm >}}efb{{< /glossterm >}} device. On this page we explain how to add an {{< glossterm >}}efb{{< /glossterm >}} device to an aircraft. If you wish to know more about creating apps for the device, please see the main {{< glossterm >}}efb{{< /glossterm >}} documentation here:

-   [Electronic Flight Bag API](../../../../../programming-apis/efb/electronic-flight-bag-api/)

It should be noted that you do not *have* to add an {{< glossterm >}}efb{{< /glossterm >}} to an aircraft, as it will still be available to the user as an on screen panel when required. However to maintain the realism of the simulation it is recommended that you have the device available within the cockpit of the aircraft as well.

### Adding The Default EFB To An Aircraft

If you wish to add one of the default {{< glossterm >}}efb{{< /glossterm >}} devices to your own aircraft, then the first thing you'll need to do add a "support" into the aircraft cockpit model, and give it a node (with an appropriate name) to attach the {{< glossterm >}}efb{{< /glossterm >}} to. In the following image you can see the node isolated within the cockpit of the DA62 model:

{{< image-center
    src="images/6_Programming/EFB/efb_1_attachpoint.png"
    alt="The EFB Attach Point Node In 3DsMax" >}}

Once you have the model set up, you will need to add the display to the [attached\_objects.cfg](../../../../../content-configuration/cfg-files/attached_objects.cfg/) file within the [Presets](../../../../../content-configuration/modular-simobjects/modular-simobject-project-structure/#presets) or [Attachments](../../../../../content-configuration/modular-simobjects/modular-simobject-project-structure/#attachments) folders for the SimObject (where you place it will depend on how you have set up the aircraft). When attaching the object to your aircraft, you have a choice of two different sizes of tablets, either the 10.9" or 8.3" sizes. Mouse over the image below to see the difference between them:

{{< image-hover
    src="images/6_Programming/EFB/efb_3_size_8_3.png"
    hover="images/6_Programming/EFB/efb_3_size_10_9.png"
    alt="The Different EFB Sizes Available By Default" >}}

The paths to use for each of these device sizes are:

-   `"SimAttachments\Instruments\Asobo_Tablet_Generic\model\TABLET_Generic_8_3.xml"`
-   `"SimAttachments\Instruments\Asobo_Tablet_Generic\model\TABLET_Generic_10_9.xml"`

The actual attachment setup in the file will look something like this:

``` cpp
[SIM_ATTACHMENT.3]
attachment="SimAttachments\Instruments\Asobo_Tablet_Generic\model\TABLET_Generic_10_9.xml"
attach_to_model="interior"
attach_to_model_minsize=1
attach_to_node="ATTACH_POINT_EFB" ; Use the name of the node in your own model here
attach_to_reference_point=""
attach_offset="0,0,0"
attach_pbh="0,0,0"
attach_scale=1.0
```
