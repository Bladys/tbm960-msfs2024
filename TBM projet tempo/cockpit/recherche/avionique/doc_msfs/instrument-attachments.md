# Instrument Attachments<no value>

{{< callout context="caution" title="IMPORTANT!" icon="outline/alert-triangle" >}}

This page is currently WIP and will be improved with future updates.

{{< /callout >}}

The attachments listed here are all cockpit instruments that can be used in your own aircraft. Most of them can be used in most aircraft, regardless of the career path.


#### Behavior Parameters

In all of the following instruments, unless otherwise stated, when a **model behavior parameter** is listed, this is a *dynamic parameter* that has been created in the SimAttachment model behaviors. For example, the [Asobo_Monitoring_FCU](#asobo_monitoring_fcu) has the following in it's [Model XML](../../../../models/model-xml-properties/) file (`FCU.xml`):

``` xml
<DynamicParameters>
    <CIRCUIT_ID>1</CIRCUIT_ID>
</DynamicParameters>
```


These dynamic parameters will also need to be listed in the [attached_objects.cfg](../../../../cfg-files/attached_objects.cfg/) using the `behavior_parameter.N` parameter. Again, using the previously mentioned FCU attachment, we have this in the attached_objects.cfg:

``` cpp
[SIM_ATTACHMENT.11]
attachment="SimAttachments\Instruments\Asobo_Monitoring_FCU\model\FCU.xml"
attach_to_model="interior"
attach_to_model_minsize=0 
attach_to_node="ATTACH_POINT_FCU_01"
attach_offset=0,0,0
attach_pbh=0,0,0
attach_scale=1.0
always_execute_associate_js=1
always_execute_model_behavior=1
vcockpit_parameter.0="VCockpit01_htmlgauge00_params,?Index=1"
alias="FRONT"
behavior_parameter.0="CIRCUIT_ID,'FCU_FES'_n" ;
```


Here we are defining two parameters, the first is the one the FCU adds in the model behavior, while the second is the name of the circuit that we'll be supplying to the dynamic parameter. Both of these can now be used in your own model behavior files to control the FCU power.


#### VCockpit Parameters

In all of the following instruments, unless otherwise stated, when a **VCockpit parameter** is listed, this is something that can be used in the the [attached_objects.cfg](../../../../cfg-files/attached_objects.cfg/) using the `vcockpit_parameter.N` parameter. For example, if we look at the [Asobo_MPA_ASD57](#asobo_mpa_asd57) there are two additional VCockpit parameters, and these would be listed in the attached_objects.cfg like this:

``` cpp
[SIM_ATTACHMENT.3]
attachment="SimAttachments\Instruments\Asobo_MPA_ASD57\model\ASD57.xml"
attach_to_model="interior"
attach_to_model_minsize=0 
attach_to_node="ATTACH_POINT_MFD_AA57_02"
attach_offset=0,0,0
attach_pbh=0,0,0
attach_scale=1.0
always_execute_associate_js=1
always_execute_model_behavior=1
behavior_parameter.0="CIRCUIT_ID,13"
behavior_parameter.1="RADIO_INDEX,2"
behavior_parameter.2="XPDR_INDEX,2"
vcockpit_parameter.0="VCockpit01_htmlgauge00_params,?xpdrIndex=2&radioIndex=2"
```


It should be noted that *almost all* instrument attachments have two pre-defined VCockpit parameters created in their [panel.cfg](../../../../cfg-files/panel.cfg/) file. These are:

``` cpp
[DynamicParameters]
param.0 = "VCockpit01_htmlgauge00_file,[HTML FILE HERE]"
param.1 = "VCockpit01_htmlgauge00_params,"
```


-   `VCockpit01_htmlgauge00_file`: This is meant to contain the path to the `[instrument].html` file. This can potentially be used to look at a different HTML file, but in most cases that should not be necessary and this will not need edited or changed.

-   `VCockpit01_htmlgauge00_params`: This is meant to contain any additional parameters for the URL. By default this has no additional parameters.


### Asobo_Accelerometer_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Accelerometer_01.png" alt="Asobo_Accelerometer_01" width="10%" >}}

This is a generic accelerometer, used in the DG1001 and E330 in the simulation. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic accelerometer.

{{< /table-images >}}


### Asobo_Accelerometer_02

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Accelerometer_02.png" alt="Asobo_Accelerometer_02" width="10%" >}}

This is an generic digital accelerometer that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation, and only has a model, but no code. As such, we do not recommend using this attachment except as a visual asset, however the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_Accelerometer_03

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Accelerometer_03.png" alt="Asobo_Accelerometer_03" width="10%" >}}

This is a generic accelerometer, used in the E330 in the simulation. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic accelerometer.

{{< /table-images >}}


### Asobo_Accelerometer_03_noknob

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Accelerometer_03_noknob.png" alt="Asobo_Accelerometer_03_noknob" width="10%" >}}

This is a generic accelerometer, used in the DG1001 in the simulation. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic accelerometer.

{{< /table-images >}}


### Asobo_ADF_AS87

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_ADF_AS87.png" alt="Asobo_ADF_AS87" width="10%" >}}

This is an {{< glossterm >}}adf{{< /glossterm >}} that can be used in any aircraft. For an example, it is currently used by the C172 Classic and the Skyship in the simulation.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
<ADF_ID>1</ADF_ID>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the ADF is powered. The name of the circuit can be used if using the `'Name'_n` syntax.

-   `ADF_ID`: contains the index of the ADF channel used (1 or 2).


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_ADF_BearingIndicator_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_ADF_BearingIndicator_01.png" alt="Asobo_ADF_BearingIndicator_01" width="10%" >}}

This is a generic bearing indicator ({{< glossterm >}}adf{{< /glossterm >}}), used in the C172 Classic and Skyship in the simulation. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic ADF.

{{< /table-images >}}


### Asobo_Airspeed_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Airspeed_01.png" alt="Asobo_ADF_BearingIndicator_01" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Airspeed_02

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Airspeed_02.png" alt="Asobo_ADF_BearingIndicator_01" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Altimeter_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Altimeter_01.png" alt="Asobo_Altimeter_01" width="10%" >}}

This is a generic altimeter that can be used in any aircraft. For an example, it is currently used by the AT802, the Cabri G2, the Skyship, and may other aircraft in the simulation.

Expected behavior parameter and its default value:

``` xml
<ALTIMETER_ID>0</ALTIMETER_ID>
```


-   `ALTIMETER_ID`: Defines the is the altimeter ID to be used by this gauge. If two altimeters share the same altimeter ID, they will be synced.


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_Altimeter_02

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Altimeter_02.png" alt="Asobo_Altimeter_02" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Altimeter_03

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Altimeter_03.png" alt="Asobo_Altimeter_03" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Altimeter_4FGH10

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Altimeter_4FGH10.png" alt="Asobo_Altimeter_4FGH10" width="10%" >}}

This is an altimeter that can be used in any aircraft. For an example, it is currently used by the DG 1001 in the simulation.

Expected behavior parameter and its default value:

``` xml
<ALTIMETER_ID>0</ALTIMETER_ID>
```


-   `ALTIMETER_ID`: Defines the is the altimeter ID to be used by this gauge. If two altimeters share the same altimeter ID, they will be synced.


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_Ammeter_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Ammeter_01.png" alt="Asobo_Attitude_Indicator_01" width="10%" >}}

This is a generic analog ammeter, used in the 208B and Skyship in the simulation. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic ammeter.

{{< /table-images >}}


### Asobo_Attitude_Indicator_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Attitude_Indicator_01.png" alt="Asobo_Attitude_Indicator_01" width="10%" >}}

This is a generic attitude indicator, used in the 208B and Skyship in the simulation. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic attitude indicator.

{{< /table-images >}}


### Asobo_Attitude_Indicator_02

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Attitude_Indicator_02.png" alt="Asobo_Attitude_Indicator_02" width="10%" >}}

This is a generic attitude indicator, used in the Cabri G2 in the simulation. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic attitude indicator.

{{< /table-images >}}


### Asobo_Attitude_Indicator_03

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Attitude_Indicator_03.png" alt="Asobo_Attitude_Indicator_03" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Attitude_Indicator_04

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Attitude_Indicator_04.png" alt="Asobo_Attitude_Indicator_04" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Attitude_Indicator_05

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Attitude_Indicator_05.png" alt="Asobo_Attitude_Indicator_05" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Attitude_Indicator_06

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Attitude_Indicator_06.png" alt="Asobo_Attitude_Indicator_06" width="10%" >}}

Coming soon.

{{< /table-images >}}


### Asobo_Attitude_Indicator_AS2610

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Attitude_Indicator_AS2610.png" alt="Asobo_Attitude_Indicator_AS2610" width="10%" >}}

Coming soon.

{{< /table-images >}}


### Asobo_Attitude_Indicator_AS321

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Attitude_Indicator_AS321.png" alt="Asobo_Attitude_Indicator_AS321" width="10%" >}}

This is an attitude indicator that can be used in any aircraft. For an example, it is currently used by the H125 in the simulation.

Expected behavior parameter and its default value:

``` xml
<CIRCUIT_ID>0</CIRCUIT_ID>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the indicator is powered. The name of the circuit can be used if using the `'Name'_n` syntax.


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_Attitude_Indicator_G5

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Attitude_Indicator_G5.png" alt="Asobo_Attitude_Indicator_G5" width="10%" >}}

This is an attitude indicator that can be used in any aircraft.

Expected behavior parameter and its default value:

``` xml
<CIRCUIT_ID>0</CIRCUIT_ID>
<ID>1</ID>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the indicator is powered. The name of the circuit can be used if using the `'Name'_n` syntax.

-   `ID`: Contains the index of the G5 to use. This is used to support multiple G5s, each with their own ID (between 1 and 3 only).


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_AudioPanel_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_AudioPanel_01.png" alt="Asobo_AudioPanel_01" width="10%" >}}

This is an generic audio panel that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation, and only has a model, but no code. As such, we do not recommend using this attachment except as a visual asset, however the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_AudioPanel_02

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_AudioPanel_02.png" alt="Asobo_AudioPanel_02" width="10%" >}}

This is a generic audio panel that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation, and only has a model, but no code. As such, we do not recommend using this attachment except as a visual asset, however the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_AudioPanel_03

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_AudioPanel_03.png" alt="Asobo_AudioPanel_03" width="10%" >}}

This is a generic audio panel that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation, and only has a model, but no code. As such, we do not recommend using this attachment except as a visual asset, however the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_AudioPanel_AS28

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_AudioPanel_AS28.png" alt="Asobo_AudioPanel_AS28" width="10%" >}}

Coming soon.

{{< /table-images >}}


### Asobo_AUDIOPANEL_AS340

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_AUDIOPANEL_AS340.png" alt="Asobo_AudioPanel_03" width="10%" >}}

This is a generic audio panel that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation, and only has a model, but no code. As such, we do not recommend using this attachment except as a visual asset, however the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_AudioPanel_G350

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_AudioPanel_G350.png" alt="Asobo_AudioPanel_G350" width="10%" >}}

This is an audio panel that can be used in any aircraft. For an example, it is currently used by the H125 in the simulation.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
<EMISSIVE_INTENSITY>1</EMISSIVE_INTENSITY>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `EMISSIVE_INTENSITY`: Contains a factor that can be used to affect the intensity of the decals emissives..


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_AUTOPILOT_AS50

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_AUTOPILOT_AS50.png" alt="Asobo_AUTOPILOT_AS50" width="10%" >}}

This is an generic autopilot panel that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation, and only has a model, but no code. As such, we do not recommend using this attachment except as a visual asset, however the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_Autopilot_AS65

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Autopilot_AS65.png" alt="Asobo_Autopilot_AS65" width="10%" >}}

This is an generic autopilot panel that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation, and only has a model, but no code. As such, we do not recommend using this attachment except as a visual asset, however the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_Autopilot_AS140

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Autopilot_AS140.png" alt="Asobo_Autopilot_AS140" width="10%" >}}

This is an autopilot panel that can be used in any aircraft. It is not currently used in any aircraft in the simulation

Expected behavior parameters and their default values:

``` xml
<SCREEN_EMISSIVE_CODE>1</SCREEN_EMISSIVE_CODE>
<BUTTON_EMISSIVE_FACTOR>0.2</BUTTON_EMISSIVE_FACTOR>
```


-   `SCREEN_EMISSIVE_CODE`: This can be used to override the default logic of the emissive of the screen. If not set, the default logic will automatically tune the brightness to 1.
-   `BUTTON_EMISSIVE_FACTOR`: Contains a factor that can be used to affect the intensity of the emissives used by the buttons.


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_Autopilot_G305

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Autopilot_G305.png" alt="Asobo_Autopilot_G305" width="10%" >}}

This is an generic autopilot panel that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation, and only has a model, but no code. As such, we do not recommend using this attachment except as a visual asset, however the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_Autopilot_G307_NoYawDamper

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Autopilot_G307_NoYawDamper.png" alt="Asobo_Autopilot_G307_NoYawDamper" width="10%" >}}

This is a main autopilot panel that can be used in any aircraft. For an example, it is currently used by the X-Cub in the simulation.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
<POTENTIOMETER>1</POTENTIOMETER>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the decal emissives are powered. The name of the circuit can be used if using the `'Name'_n` syntax. Note that if the circuit ID is ommited (ie: you use a self closing `<CIRCUIT_ID />` for the element), then the panel will check `CIRCUIT GENERAL PANEL ON` for power verification.
-   `POTENTIOMETER`: Contains the index of the potentiometer to use for the decal brightness.


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_Autopilot_G307_YawDamper

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Autopilot_G307_YawDamper.png" alt="Asobo_Autopilot_G307_YawDamper" width="10%" >}}

This is a a main autopilot panel that can be used in any aircraft. Currently this asset is *visual only* and contains no behaviors or panel setup. However the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_Autopilot_G700

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Autopilot_G700.png" alt="Asobo_Autopilot_G700" width="10%" >}}

This is a main autopilot panel that can be used in any aircraft. For an example, it is currently used by the 208B in the simulation.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the decal emissives are powered. The name of the circuit can be used if using the `'Name'_n` syntax.


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_CDI_With_Glide_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_CDI_With_Glide_01.png" alt="Asobo_CDI_With_Glide_01" width="10%" >}}

This is an analogue course deviation indicator - with glide-slop indication - that can be used in any aircraft. For an example, it is currently used by the C172 Classic and the Cabri G2 in the simulation.

Expected behavior parameters and their default values:

``` xml
<NAV_ID>1</NAV_ID>
```


-   `NAV_ID`: Contains the nav channel used by the instrument.


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_CDI_Without_Glide_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_CDI_Without_Glide_01.png" alt="Asobo_CDI_Without_Glide_01" width="10%" >}}

This is an analogue course deviation indicator (with no glide slope indication) that can be used in any aircraft. This is currently not used in any of the default aircraft in the simulation.

Expected behavior parameters and their default values:

``` xml
<NAV_ID>1</NAV_ID>
```


-   `NAV_ID`: Contains the nav channel used by the instrument.


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_Clock_Analogic_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Clock_Analogic_01.png" alt="Asobo_Monitoring_ASMiniVigilus" width="10%" >}}

This is an analogue clock that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation, and only has a model, but no code. As such, we do not recommend using this attachment except as a visual asset, however the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_Clock_Analogic_02

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Clock_Analogic_02.png" alt="Asobo_Clock_Analogic_02" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Clock_AS803

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Clock_AS803.png" alt="Asobo_Clock_AS803" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Clock_Digital_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Clock_Digital_01.png" alt="Asobo_Clock_Digital_01" width="10%" >}}

This is a digital clock that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation, and only has a model, but no code. As such, we do not recommend using this attachment except as a visual asset, however the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_COM_T92

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_COM_T92.png" alt="Asobo_COM_T92" width="10%" >}}

Coming soon.

{{< /table-images >}}


### Asobo_COMNAV_AS155

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_COMNAV_AS155.png" alt="Asobo_COMNAV_AS155" width="10%" >}}

This is a communication and navigation panel that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic ComNav.

{{< /table-images >}}


### Asobo_COMNAV_AS196

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_COMNAV_AS196.png" alt="Asobo_COMNAV_AS196" width="10%" >}}

This is a communication and navigation panel that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation, and only has a model, but no code. As such, we do not recommend using this attachment except as a visual asset, however the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_COMNAV_B787

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_COMNAV_B787.png" alt="Asobo_COMNAV_B787" width="10%" >}}

This is a communication and navigation panel that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation, and only has a model, but no code. As such, we do not recommend using this attachment except as a visual asset, however the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_Compass_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Compass_01.png" alt="Asobo_Compass_01" width="10%" >}}

This is a generic analogue compass. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic compass.

{{< /table-images >}}


### Asobo_Compass_02

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Compass_02.png" alt="Asobo_Compass_02" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Compass_AS2300

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Compass_AS2300.png" alt="Asobo_Compass_AS2300" width="10%" >}}

This is a generic analogue compass. For an example, it is currently used by the AT 802 and the DG 1001 in the simulation. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic compass.

{{< /table-images >}}


### Asobo_ELT_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_ELT_01.png" alt="Asobo_Compass_AS2300" width="10%" >}}

Coming soon.

{{< /table-images >}}


### Asobo_FMC_B737

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_FMC_B787.png" alt="Asobo_FMC_B737" width="10%" >}}

This is a generic flight management computer that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation, and only has a model, but no code. As such, we do not recommend using this attachment except as a visual asset, however the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_FMC_B787

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_FMC_B787.png" alt="Asobo_FMC_B787" width="10%" >}}

This is a generic flight model computer and is not currently used by any aircraft in the simulation. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic FMC.

{{< /table-images >}}


### Asobo_FMC_CJ4

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_FMC_CJ4.png" alt="Asobo_FMC_CJ4" width="10%" >}}

This is a generic flight model computer and is not currently used by any aircraft in the simulation. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic FMC.

{{< /table-images >}}


### Asobo_FMC_Frame_Black

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_FMC_Frame_Black.png" alt="Asobo_FMC_Frame_Black" width="10%" >}}

This is a generic flight model computer and is not currently used by any aircraft in the simulation. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic compass.

{{< /table-images >}}


### Asobo_FMC_Frame_Grey

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_FMC_Frame_Grey.png" alt="Asobo_FMC_Frame_Grey" width="10%" >}}

This is a generic flight model computer and is not currently used by any aircraft in the simulation. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic FMC.

{{< /table-images >}}


### Asobo_Fuel_Digital_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Fuel_Digital_01.png" alt="Asobo_Fuel_Digital_01" width="10%" >}}

This is a generic digital fuel gauge that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation, and only has a model, but no code. As such, we do not recommend using this attachment except as a visual asset, however the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_Fuel_Digital_02

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Fuel_Digital_02.png" alt="Asobo_Fuel_Digital_02" width="10%" >}}

This is a generic digital fuel display and is not currently used by any aircraft in the simulation. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic fuel display.

{{< /table-images >}}


### Asobo_Fuel_Gauge_Double_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Fuel_Gauge_Double_01.png" alt="Asobo_Fuel_Gauge_Double_01" width="10%" >}}

This is an analogue fuel level indicator that can be used in any aircraft. For an example, it is currently used by the C172 Classic in the simulation.

Expected behavior parameters and their default values:

``` xml
<TANK_ID_1>1</TANK_ID_1>
<TANK_ID_2>1</TANK_ID_2>
```


-   `TANK_ID_1`: Contains the index of the first tank to get the fuel level from. The name of the tank can be used if using the `'Name'_n` syntax.
-   `TANK_ID_2`: Contains the index of the second tank to get the fuel level from. The name of the tank can be used if using the `'Name'_n` syntax.


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_FuelFlow_EGT_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_FuelFlow_EGT_01.png" alt="Asobo_FuelFlow_EGT_01" width="10%" >}}

This is an analogue fuel flow and exhaust gas indicator that can be used in any aircraft. For an example, it is currently used by the C172 Classic in the simulation.

Expected behavior parameters and their default values:

``` xml
<MIN_VALUE_EGT>1250</MIN_VALUE_EGT>
<MAX_VALUE_EGT>1650</MAX_VALUE_EGT>
```


-   `MIN_VALUE_EGT`: should be the {{< glossterm >}}egt{{< /glossterm >}} (in Fahrenheit) for the lowest needle position.
-   `MAX_VALUE_EGT`: should be the {{< glossterm >}}egt{{< /glossterm >}} (Fahrenheit) for the highest needle position.
-   **NOTE**: these Min/Max are generally not dynamic parameters, as they are often written directly on the gauge which means that these bounds will not be able to change. This is not the case here as the only indication is 25 F DIV which gives you the total range between min and max (16 25F divisions = 400F), but not that min and max.


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_Garmin_Common

This sim attachment is a "special" case within the included attachments. It is not designed to be attached directly within an aircraft, but is instead simply a collection of textures and model behavior files that are used by *other* attachments. As such, they should not be used, unless you are setting things up to use them as part of another Sim Attachment.


### Asobo_GPS_G96

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_GPS_G96.png" alt="Asobo_GPS_G96" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_GPS_G196

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_GPS_G196.png" alt="Asobo_GPS_G196" width="10%" >}}

This is a GPS screen that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation, and only has a model, but no code. As such, we do not recommend using this attachment except as a visual asset, however the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_Heading_Indicator_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Heading_Indicator_01.png" alt="Asobo_Heading_Indicator_01" width="10%" >}}

This is a main autopilot panel that can be used in any aircraft. For an example, it is currently used by the AT 802 and Cabr iG2 in the simulation.

Expected behavior parameters and their default values:

``` xml
<HEADING_ID>1</HEADING_ID>
```


-   `HEADING_ID`: Contains the index of the heading indicator used. Multiple Heading indicators sharing the same ID value will be syncronized.


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_Heading_Indicator_Two_Knobs

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Heading_Indicator_Two_Knobs.png" alt="Asobo_Heading_Indicator_Two_Knobs" width="10%" >}}

This is a generic heading indicator. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic indicator.

{{< /table-images >}}


### Asobo_Hourmeter_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Heading_Indicator_Two_Knobs.png" alt="Asobo_Heading_Indicator_Two_Knobs" width="10%" >}}

This is a generic heading indicator. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic indicator.

{{< /table-images >}}


### Asobo_Hourmeter_02

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Hourmeter_02.png" alt="Asobo_Hourmeter_02" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_HSI_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_HSI_01.png" alt="Asobo_HSI_01" width="10%" >}}

This is an {{< glossterm >}}hsi{{< /glossterm >}} that can be used in any aircraft. It is currently not used by any of the default aircraft in the simulation.

Expected behavior parameter and its default value:

``` xml
<NAV_ID>1</NAV_ID>
```


-   `NAV_ID`: contains the index of the NAV channel used (1 to 3).


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_HSI_AS525

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_HSI_AS525.png" alt="Asobo_HSI_AS525" width="10%" >}}

This is an analogue {{< glossterm >}}hsi{{< /glossterm >}} indicator that can be used in any aircraft. For an example, it is currently used by the H125 in the simulation.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
<NAV_ID1>1</NAV_ID1>
<NAV_ID2>2</NAV_ID2>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the indicator is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `NAV_ID1`: Contains contain the ID of the first NAV channel used by the gauge.
-   `NAV_ID2`: Contains contain the ID of the second NAV channel used by the gauge.


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_HSI_Digital_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_HSI_Digital_01.png" alt="Asobo_HSI_Digital_01" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Lever_BannerRelease

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Lever_BannerRelease.png" alt="Asobo_Lever_BannerRelease" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Lever_LandingGearFloats_Box

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Lever_LandingGearFloats_Box.png" alt="Asobo_Lever_LandingGearFloats_Box" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Lever_LandingGearFloats_Round

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Lever_LandingGearFloats_Round.png" alt="Asobo_Lever_LandingGearFloats_Round" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Lever_LandingGearSafetyPump

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Lever_LandingGearSafetyPump.png" alt="Asobo_Lever_LandingGearSafetyPump" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Lever_LandingGearSkis_Box

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Lever_LandingGearSkis_Box.png" alt="Asobo_Lever_LandingGearSkis_Box" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Lever_WaterRudder

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Lever_WaterRudder.png" alt="Asobo_Lever_WaterRudder" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Light_NavStrobe_Left_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Light_NavStrobe_Left_01.png" alt="Asobo_Light_NavStrobe_Left_01" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Light_NavStrobe_Right_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Light_NavStrobe_Right_01.png" alt="Asobo_Light_NavStrobe_Right_01" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Magneto_L_R_Both

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Magneto_L_R_Both.png" alt="Asobo_Magneto_L_R_Both" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_MFD_LX8030

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MFD_LX8030.png" alt="Asobo_MFD_LX8030" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Monitoring_AS_50T

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Monitoring_AS_50T.png" alt="Asobo_Monitoring_AS_50T" width="10%" >}}

This is a main display panel that can be used in any aircraft. For an example, it is currently used by the AT 802 in the simulation.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
<BOUNCE_POTENTIOMETER>1</BOUNCE_POTENTIOMETER>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `BOUNCE_POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the screen (the brightness will be written within the potentiometer which can then be used within the lights definition).


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, Generic/Monitoring/MVP50/mvp50.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default.


{{< /table-images >}}


### Asobo_Monitoring_AS900

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Monitoring_AS900.png" alt="Asobo_Monitoring_AS900" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Monitoring_ASD10

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Monitoring_ASD10.png" alt="Asobo_Monitoring_ASD10" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Monitoring_ASMiniVigilus

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Monitoring_ASMiniVigilus.png" alt="Asobo_Monitoring_ASMiniVigilus" width="10%" >}}

This is a "mini" version of the Vigilus monitoring screen that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation, and only has a model, but no code. As such, we do not recommend using this attachment except as a visual asset.

{{< /table-images >}}


### Asobo_Monitoring_ASVigilus

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Monitoring_ASVigilus.png" alt="Asobo_Monitoring_ASVigilus" width="10%" >}}

This is a Vigilus monitoring screen that can be used in any aircraft. Currently it is unused by any of the default aircraft in the simulation.

Expected behavior parameter and its default value:

``` xml
 <CIRCUIT_ID>39</CIRCUIT_ID>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, Generic/Monitoring/ASVigilus/ASVigilus.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default.


{{< /table-images >}}


### Asobo_Monitoring_FCU

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Monitoring_FCU.png" alt="Asobo_Monitoring_FCU" width="10%" >}}

This is a generic Flight Control Unit that can be used in any aircraft. For an example, it is currently used by the DG 1001 in the simulation.

Expected behavior parameter and its default value:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, Generic/Monitoring/FES-FCU/FES-FCU.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default.


{{< /table-images >}}


### Asobo_Monitoring_GenericSquare

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Monitoring_GenericSquare.png" alt="Asobo_Monitoring_GenericSquare" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Monitoring_OilTemp_Press_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Monitoring_OilTemp_Press_01.png" alt="Asobo_Monitoring_OilTemp_Press_01" width="10%" >}}

This is a generic analogue gauge for monitoring the oil temperature and pressure. For an example, it is currently used by the C172 Classic in the simulation. This SimAttachment is "plug and play" and does not require any additional setup.

{{< /table-images >}}


### Asobo_Monitoring_Temperature_ASTM1R

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Monitoring_Temperature_ASTM1R.png" alt="Asobo_Monitoring_Temperature_ASTM1R" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Monitoring_Vaccum_Amp_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Monitoring_Vaccum_Amp_01.png" alt="Asobo_Monitoring_Vaccum_Amp_01" width="10%" >}}

This is a generic analogue vacuum and ampmeter indicator. For an example, it is currently used by the C172 Classic in the simulation.

Expected behavior parameter and its default value:

``` xml
<BATTERY_ID>1</BATTERY_ID>
```


-   `BATTERY_ID`: Contains the index of the battery to use. The name of the battery can be used if using the `'Name'_n` syntax.


This is not a VCockpit, and as such does not support any VCockpit parameters or `panel.xml` values.

{{< /table-images >}}


### Asobo_MPA_Aera

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_Aera.png" alt="Asobo_MPA_Aera" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_MPA_AS_XL

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_AS_XL.png" alt="Asobo_MPA_AS_XL" width="10%" >}}

This is small information display for use in hot air balloons. For an example, it is currently used by the FlyDoo in the simulation.

This attachment neither defines nor requires any additional behavior parameters.

The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, HotAirBalloon/Syride/Syride.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default.


{{< /table-images >}}


### Asobo_MPA_ASD57

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_ASD57.png" alt="Asobo_MPA_ASD57" width="10%" >}}

This is the ASD57 radio/transponder that can be used in any aircraft. For an example, it is currently used by the DG 1001 in the simulation.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
<RADIO_INDEX>1</RADIO_INDEX>
<XPDR_INDEX>1</XPDR_INDEX>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `RADIO_INDEX`: Contains the index of the radio. It is used to identify which radio index should be used when using functions related to COM frequencies. It has to match the VCockpit parameter, explained below.
-   `XPDR_INDEX`: Contains the index of the transponder. It is used to identify which transponder index should be used when using functions related to transponder frequencies. It has to match the VCockpit parameter, explained below.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, Generic/Radios/ASD57/ASD57.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default but will require the following parameter definitions in the [attached_objects.cfg](../../../../cfg-files/attached_objects.cfg/) (see [VCockpit Parameters](#vcockpit-parameters), above, for more information).
    -   `radioIndex` - This allows you to specify the radio index, which can be necessary if you want multiple instances of this panel running with separate radios.
    -   `xpdrIndex` - This allows you to specify the transponder index, which can be necessary if you want multiple instances of this panel running with separate transponders.


{{< /table-images >}}


### Asobo_MPA_ASEvo

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_ASEvo.png" alt="Asobo_MPA_ASEvo" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_MPA_ASX9000

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_ASX9000.png" alt="Asobo_MPA_ASX9070" width="10%" >}}

This is a a main display panel that can be used in any aircraft. Currently this asset is *visual only* and contains no behaviors or panel setup. However the model is fully finished and you can use tools like the [VS Code Extension](../../../../../sdk-tools/vs-code-extension/) to find the node names used and create your own behaviours and panel XML if you wish.

{{< /table-images >}}


### Asobo_MPA_ASX9070

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_ASX9070.png" alt="Asobo_MPA_ASX9070" width="10%" >}}

This is a a main display panel that can be used in any aircraft. For an example, it is currently used by the DG 1001 in the simulation.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
<BOUNCE_POTENTIOMETER>1</BOUNCE_POTENTIOMETER>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `BOUNCE_POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the screen (the brightness will be written within the potentiometer which can then be used within the lights definition).


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, Generic/Radios/ASD57/ASD57.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default.


{{< /table-images >}}


### Asobo_MPA_CJ4

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_CJ4.png" alt="Asobo_MPA_CJ4" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_MPA_G3X_Mini

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_G3X_Mini.png" alt="Asobo_MPA_G3X_Mini" width="10%" >}}

This is a "mini" version of the Garmin G3X display that can be used in any aircraft. For an example, it is currently used by the Extra 330LT in the simulation.

Expected behavior parameters and their default values:

``` xml
CIRCUIT_ID>1</CIRCUIT_ID>
<POTENTIOMETER>1</POTENTIOMETER>
<BOUNCE_POTENTIOMETER>1</BOUNCE_POTENTIOMETER>
<HTML_EVENT_ID>1</HTML_EVENT_ID>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the emissive component of the decals.
-   `BOUNCE_POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the screen (the brightness will be written within the potentiometer which can then be used within the lights definition).
-   `HTML_EVENT_ID`: Contains the index of this instance of the G3X mini. It can be used when there are multiples instances of the G3X to to ensure that interacting with one doesn't interact with the other. It must match with the `Index` in the VCockpit parameters.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, NavSystems/G3XTouchv2/G3XTouch.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default but will require the following parameter definition in the [attached_objects.cfg](../../../../cfg-files/attached_objects.cfg/) (see [VCockpit Parameters](#vcockpit-parameters), above, for more information).
    -   `Index` - This allows you to specify a unique index for the display, allowing you to differentiate between multiple instances of the G3X mini (if there are more than 1), which can be use to separate their brightness levels. Must match the value given in the `<HTML_EVENT_ID>` behavior parameter.


For more information and additional setup details please see the following page on the MSFS Avionics Framework website:

-   [G3X](https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/g3xtouch/overview)


{{< /table-images >}}


### Asobo_MPA_G3X_Touch

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_G3X_Touch.png" alt="Asobo_MPA_G3X_Touch" width="10%" >}}

This is a Garmin G3X Touch display that can be used in any aircraft. For an example, it is currently used by the CubCrafters X Cub in the simulation.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
<BOUNCE_POTENTIOMETER>1</BOUNCE_POTENTIOMETER>
<BACKLIGHT_ID>1</BACKLIGHT_ID>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `BOUNCE_POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the screen (the brightness will be written within the potentiometer which can then be used within the lights definition).
-   `BACKLIGHT_ID`: Contains the index of this instance of the G3X. It can be used when there are multiples instances of the G3X to control their backlighting separately. It must match with the `Index` in the VCockpit parameters.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, NavSystems/G3XTouchv2/G3XTouch.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default but will require the following parameter definition in the [attached_objects.cfg](../../../../cfg-files/attached_objects.cfg/) (see [VCockpit Parameters](#vcockpit-parameters), above, for more information).
    -   `Index` - This allows you to specify a unique index for the display, allowing you to differentiate between multiple instances of the G3X (if there are more than 1), which can be use to separate their brightness levels. Must match the value given in the `<BACKLIGHT_ID>` behavior parameter.


For more information and additional setup details please see the following page on the MSFS Avionics Framework website:

-   [G3X](https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/g3xtouch/overview)


{{< /table-images >}}


### Asobo_MPA_G1000_AudioPanel

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_G1000_AudioPanel.png" alt="Asobo_MPA_G1000_AudioPanel" width="10%" >}}

This is an audio panel that is meant to be used in conjunction with one of the Garmin G1000 displays. For an example, it is currently used by the Cessna 172 Skyhawk and other default aircraft in the simulation.

Expected behavior parameters and their default values:

``` xml
<POTENTIOMETER>1</POTENTIOMETER>
<CIRCUIT_ID>1</CIRCUIT_ID>
```


-   `POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the emissive component of the decals.
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, NavSystems/WTG1000v2/PFD/WTG1000_PFD.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default.


{{< /table-images >}}


### Asobo_MPA_G1000_Autopilot_NoYawDamper

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_G1000_Autopilot_NoYawDamper.png" alt="Asobo_MPA_G1000_Autopilot_NoYawDamper" width="10%" >}}

This is a version of the Garmin G1000 display - with an autopilot panel and *no* yaw damper button - that can be used in any aircraft. For an example, it is currently used by the Cessna 172 Skyhawk in the simulation.

Expected behavior parameters and their default values:

``` xml
<POTENTIOMETER>1</POTENTIOMETER>
<AMBIENT_POTENTIOMETER>1</AMBIENT_POTENTIOMETER>
<CIRCUIT_ID>1</CIRCUIT_ID>
<ALTITUDE_ID>0</ALTITUDE_ID>
<ADDITIONAL_EMISSIVE_FACTOR>1</ADDITIONAL_EMISSIVE_FACTOR>
```


-   `POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the emissive component of the decals.
-   `AMBIENT_POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the screen (the brightness will be written within the potentiometer which can then be used within the lights definition).
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `ALTITUDE_ID`: Contains the index of the panel altimeter, allowing you to have multiple G1000 (or other altimeters) with their separate settings.
-   `ADDITIONAL_EMISSIVE_FACTOR`: Can contain some custom calculation that will affect *both* the screen and the emissive decal brightness. The default value of 1 means it doesn't change the calculated value.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, NavSystems/WTG1000v2/PFD/WTG1000_PFD.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default.


For more information and additional setup details please see the following page on the MSFS Avionics Framework website:

-   [G1000](https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/g1000/overview)


{{< /table-images >}}


### Asobo_MPA_G1000_Autopilot_YawDamper

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_G1000_Autopilot_YawDamper.png" alt="Asobo_MPA_G1000_Autopilot_YawDamper" width="10%" >}}

This is a version of the Garmin G1000 display - with an autopilot panel and a yaw damper button - that can be used in any aircraft. For an example, it is currently used by the DA62 in the simulation.

Expected behavior parameters and their default values:

``` xml
<POTENTIOMETER>1</POTENTIOMETER>
<AMBIENT_POTENTIOMETER>1</AMBIENT_POTENTIOMETER>
<CIRCUIT_ID>1</CIRCUIT_ID>
<ALTITUDE_ID>0</ALTITUDE_ID>
<ADDITIONAL_EMISSIVE_FACTOR>1</ADDITIONAL_EMISSIVE_FACTOR>
```


-   `POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the emissive component of the decals.
-   `AMBIENT_POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the screen (the brightness will be written within the potentiometer which can then be used within the lights definition).
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `ALTITUDE_ID`: Contains the index of the panel altimeter, allowing you to have multiple G1000 (or other altimeters) with their separate settings.
-   `ADDITIONAL_EMISSIVE_FACTOR`: Can contain some custom calculation that will affect *both* the screen and the emissive decal brightness. The default value of 1 means it doesn't change the calculated value.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, NavSystems/WTG1000v2/PFD/WTG1000_PFD.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default.


For more information and additional setup details please see the following page on the MSFS Avionics Framework website:

-   [G1000](https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/g1000/overview)


{{< /table-images >}}


### Asobo_MPA_G1000_ControlPad

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_G1000_ControlPad.png" alt="Asobo_MPA_G1000_ControlPad" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_MPA_G1000_NoAutopilot

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_G1000_NoAutopilot.png" alt="Asobo_MPA_G1000_NoAutopilot" width="10%" >}}

This is a version of the Garmin G1000 display - with *no* autopilot panel - that can be used in any aircraft. This panel is currently not used by any default aircraft in the simulation.

Expected behavior parameters and their default values:

``` xml
<POTENTIOMETER>1</POTENTIOMETER>
<AMBIENT_POTENTIOMETER>1</AMBIENT_POTENTIOMETER>
<CIRCUIT_ID>1</CIRCUIT_ID>
<ADDITIONAL_EMISSIVE_FACTOR>1</ADDITIONAL_EMISSIVE_FACTOR>
```


-   `POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the emissive component of the decals.
-   `AMBIENT_POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the screen (the brightness will be written within the potentiometer which can then be used within the lights definition).
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `ADDITIONAL_EMISSIVE_FACTOR`: Can contain some custom calculation that will affect *both* the screen and the emissive decal brightness. The default value of 1 means it doesn't change the calculated value.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, NavSystems/WTG1000v2/PFD/WTG1000_PFD.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default.


For more information and additional setup details please see the following page on the MSFS Avionics Framework website:

-   [G1000](https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/g1000/overview)


{{< /table-images >}}


### Asobo_MPA_G1000_NoAutopilot_Alt_Hdg_Knobs

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_G1000_NoAutopilot_Alt_Hdg_Knobs.png" alt="Asobo_MPA_G1000_NoAutopilot_Alt_Hdg_Knobs" width="10%" >}}

This is a version of the Garmin G1000 display - without an autopilot panel but with altitude and heading knobs - that can be used in any aircraft. For an example, it is currently used by the Cessna 172 Skyhawk in the simulation.

Expected behavior parameters and their default values:

``` xml
<POTENTIOMETER>1</POTENTIOMETER>
<AMBIENT_POTENTIOMETER>1</AMBIENT_POTENTIOMETER>
<CIRCUIT_ID>1</CIRCUIT_ID>
<ALTITUDE_ID>0</ALTITUDE_ID>
<ADDITIONAL_EMISSIVE_FACTOR>1</ADDITIONAL_EMISSIVE_FACTOR>
```


-   `POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the emissive component of the decals.
-   `AMBIENT_POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the screen (the brightness will be written within the potentiometer which can then be used within the lights definition).
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `ALTITUDE_ID`: Contains the index of the panel altimeter, allowing you to have multiple G1000 (or other altimeters) with their separate settings.
-   `ADDITIONAL_EMISSIVE_FACTOR`: Can contain some custom calculation that will affect *both* the screen and the emissive decal brightness. The default value of 1 means it doesn't change the calculated value.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, NavSystems/WTG1000v2/PFD/WTG1000_PFD.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default.


For more information and additional setup details please see the following page on the MSFS Avionics Framework website:

-   [G1000](https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/g1000/overview)


{{< /table-images >}}


### Asobo_MPA_G1000_NoAutopilot_NoHDG

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_G1000_NoAutopilot_Alt_Hdg_Knobs.png" alt="Asobo_MPA_G1000_NoAutopilot_NoHDG" width="10%" >}}

This is a version of the Garmin G1000 display - without an autopilot panel - that can be used in any aircraft. None of the default aircraft in the simulation currently use this panel.

Expected behavior parameters and their default values:

``` xml
<POTENTIOMETER>1</POTENTIOMETER>
<AMBIENT_POTENTIOMETER>1</AMBIENT_POTENTIOMETER>
<CIRCUIT_ID>1</CIRCUIT_ID>
<ADDITIONAL_EMISSIVE_FACTOR>1</ADDITIONAL_EMISSIVE_FACTOR>
```


-   `POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the emissive component of the decals.
-   `AMBIENT_POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the screen (the brightness will be written within the potentiometer which can then be used within the lights definition).
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `ADDITIONAL_EMISSIVE_FACTOR`: Can contain some custom calculation that will affect *both* the screen and the emissive decal brightness. The default value of 1 means it doesn't change the calculated value.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, NavSystems/WTG1000v2/PFD/WTG1000_PFD.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default.


For more information and additional setup details please see the following page on the MSFS Avionics Framework website:

-   [G1000](https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/g1000/overview)


{{< /table-images >}}


### Asobo_MPA_GenericRound

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_GenericRound.png" alt="Asobo_MPA_GenericRound" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_MPA_GNS430

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_GNS430.png" alt="Asobo_MPA_GNS430" width="10%" >}}

This is a GPS radio with NAV / COM that can be used in any aircraft. For an example, it is currently used by the Skyship 600 and other aircraft in the simulation.

Expected behavior parameters and their default values:

``` xml
<COM_INDEX>1</COM_INDEX>
<NAV_INDEX>1</NAV_INDEX>
<CIRCUIT_ID>1</CIRCUIT_ID>
<AVIONICS_CIRCUIT_ID>'avionics'_n</AVIONICS_CIRCUIT_ID>
<POTENTIOMETER>1</POTENTIOMETER>
<SCREEN_EMISSIVE_CODE>(L:AS430_ManualBrightness_Value, Percent over 100) (A:AMBIENT LIGHT SENSOR, Number) 0 4000 0.001 1 (F:MapRange) (L:AS430_ManualBrightness_Enabled, Bool) ?</SCREEN_EMISSIVE_CODE>
```


-   `COM_INDEX`: Contains the index of the COM channel (between 1 and 3).
-   `NAV_INDEX`: Contains the index of the NAV channel (between 1 and 3).
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `AVIONICS_CIRCUIT_ID`: Contains the index of the avionics circuit to use. For reasons related to backwards compatibility, you have to link the state of the `CIRCUIT_ID` to the avionics + the volume of the COM, which is why this parameter is used.
-   `POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the emissive component of the decals.
-   `SCREEN_EMISSIVE_CODE`: This can be used to override the default logic of the emissive of the screen. If not set, the default logic will automatically tune the brightness based on the current light conditions.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, NavSystems/WTGNSv2/WT430/WT430.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default but will require the following parameter definition in the [attached_objects.cfg](../../../../cfg-files/attached_objects.cfg/) (see [VCockpit Parameters](#vcockpit-parameters), above, for more information).
    -   `NavIndex` - Sets the NAV channel for the JavaScript side of the panel.
    -   `ComIndex` - Sets the COM channel for the JavaScript side of the panel.


For more information and additional setup details please see the following page on the MSFS Avionics Framework website:

-   [GNS](https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/gns/overview)


{{< /table-images >}}


### Asobo_MPA_GNS530

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_GNS530.png" alt="Asobo_MPA_GNS530" width="10%" >}}

This is a GPS radio with NAV / COM that can be used in any aircraft. For an example, it is currently used by the Cessna 172 Classic in the simulation.

Expected behavior parameters and their default values:

``` xml
<COM_INDEX>1</COM_INDEX>
<NAV_INDEX>1</NAV_INDEX>
<CIRCUIT_ID>1</CIRCUIT_ID>
<POTENTIOMETER>1</POTENTIOMETER>
<SCREEN_EMISSIVE_CODE>(L:AS530_ManualBrightness_Value, Percent over 100) (A:AMBIENT LIGHT SENSOR, Number) 1 4000 0.001 1 (F:MapRange) (L:AS530_ManualBrightness_Enabled, Bool) ?</SCREEN_EMISSIVE_CODE>
```


-   `COM_INDEX`: Contains the index of the COM channel (between 1 and 3).
-   `NAV_INDEX`: Contains the index of the NAV channel (between 1 and 3).
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the emissive component of the decals.
-   `SCREEN_EMISSIVE_CODE`: This can be used to override the default logic of the emissive of the screen. If not set, the default logic will automatically tune the brightness based on the current light conditions.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, NavSystems/WTGNSv2/WT530/WT530.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default but will require the following parameter definition in the [attached_objects.cfg](../../../../cfg-files/attached_objects.cfg/) (see [VCockpit Parameters](#vcockpit-parameters), above, for more information).
    -   `NavIndex` - Sets the NAV channel for the JavaScript side of the panel.
    -   `ComIndex` - Sets the COM channel for the JavaScript side of the panel.


For more information and additional setup details please see the following page on the MSFS Avionics Framework website:

-   [GNS](https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/gns/overview)


{{< /table-images >}}


### Asobo_MPA_GTN650

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_GTN650.png" alt="Asobo_MPA_GNS530" width="10%" >}}

This is a transponder that can be used in any aircraft. For an example, it is currently used by the Cabri and other aircraft in the simulation.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
<COM_ID>1</COM_ID>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `COM_ID`: Contains the index of the COM channel (between 1 and 3).


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, NavSystems/WTGNSv2/WT530/WT530.html`
-   `VCockpit01_htmlgauge00_params`


{{< /table-images >}}


### Asobo_MPA_Longitude

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_MPA_Longitude.png" alt="Asobo_MPA_Longitude" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Radar_Altimeter_AS416

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Radar_Altimeter_AS416.png" alt="Asobo_Radar_Altimeter_AS416" width="10%" >}}

This is a generic analogue radar altimeter gauge. For an example, it is currently used by the H125 in the simulation. This SimAttachment is "plug and play" and does not require any additional setup.

{{< /table-images >}}


### Asobo_Radio_Com_AS92

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Radio_Com_AS92.png" alt="Asobo_Radio_Com_AS92" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Radio_Com_AS196

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Radio_Com_AS196.png" alt="Asobo_Radio_Com_AS196" width="10%" >}}

This is a simple radio that can be used in any aircraft. For an example, it is currently used by the Skyship 600 in the simulation.

Expected behavior parameters and their default values:

``` xml
<COM_ID>1</COM_ID>
<CIRCUIT_ID>1</CIRCUIT_ID>
```


-   `COM_ID`: Contains the index of the COM channel (between 1 and 3).
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, Helicopters/AS650/dist/AS650.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default.


{{< /table-images >}}


### Asobo_Radio_Com_AS760

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Radio_Com_AS760.png" alt="Asobo_Radio_Com_AS760" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Radio_Com_AS6201

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Radio_Com_AS6201.png" alt="Asobo_Radio_Com_AS6201" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Radio_Com_G225

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Radio_Com_G225.png" alt="Asobo_Radio_Com_G225" width="10%" >}}

This is a Garmin G225 radio that can be used in any aircraft. For an example, it is currently used by the AT802 in the simulation.

Expected behavior parameters and their default values:

``` xml
<COM_ID>1</COM_ID>
<CIRCUIT_ID>1</CIRCUIT_ID>
```


-   `COM_ID`: Contains the index of the com channel (between 1 and 3).
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, Generic/Radios/AS225/AS225.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default.


{{< /table-images >}}


### Asobo_Radio_Com_Nav_G225

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Radio_Com_Nav_G225.png" alt="Asobo_Radio_Com_Nav_G225" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Radio_Com_SL30

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Radio_Com_SL30.png" alt="Asobo_Radio_Com_SL30" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Slip_Indicator_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Slip_Indicator_01.png" alt="Asobo_Slip_Indicator_01" width="10%" >}}

This is a generic analogue slip indicator. For an example, it is currently used by the E330 in the simulation. This SimAttachment is "plug and play" and does not require any additional setup.

{{< /table-images >}}


### Asobo_Slip_Indicator_02

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Slip_Indicator_02.png" alt="Asobo_Slip_Indicator_02" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Slip_Indicator_03

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Slip_Indicator_03.png" alt="Asobo_Slip_Indicator_03" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Spotlight_C4A

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Spotlight_C4A.png" alt="Asobo_Spotlight_C4A" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Tablet_Generic_8_3

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Tablet_Generic_8_3.png" alt="Asobo_Tablet_Generic_8_3" width="10%" >}}

This is a generic small {{< glossterm >}}efb{{< /glossterm >}} tablet. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic EFB.

{{< /table-images >}}


### Asobo_Tablet_Generic_10_9

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Tablet_Generic_10_9.png" alt="Asobo_Tablet_Generic_10_9" width="10%" >}}

This is a generic large {{< glossterm >}}efb{{< /glossterm >}} tablet. This SimAttachment is "plug and play" and does not require any additional setup. Simply add it to the interior of your aircraft and you should have a fully functional basic EFB.

{{< /table-images >}}


### Asobo_Tachometer_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Tachometer_01.png" alt="Asobo_Tachometer_01" width="10%" >}}

This is a generic tachometer. For an example, it is currently used by the C172 Classic in the simulation. This SimAttachment is "plug and play" and does not require any additional setup.

{{< /table-images >}}


### Asobo_Transponder_AS21

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Transponder_AS21.png" alt="Asobo_Transponder_AS21" width="10%" >}}

This is a small transponder that can be used in any aircraft. For an example, it is currently used by the Cabri in the simulation.

Expected behavior parameter and its default value:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, Generic/Transponders/AS21/AS21.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default.


{{< /table-images >}}


### Asobo_Transponder_AS76A

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Transponder_AS76A.png" alt="Asobo_Transponder_AS76A" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_Transponder_AS76C

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Transponder_AS76C.png" alt="Asobo_Transponder_AS76C" width="10%" >}}

This is a simple transponder that can be used in any aircraft. For an example, it is currently used by the Skyship 600 in the simulation.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
<POTENTIOMETER>1</POTENTIOMETER>
<DECAL_POTENTIOMETER>7</DECAL_POTENTIOMETER>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the screen.
-   `DECAL_POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the emissive component of the decals.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, Generic/Transponders/KT76C/KT76C.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default.


{{< /table-images >}}


### Asobo_Transponder_G330

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Transponder_G330.png" alt="Asobo_Transponder_G330" width="10%" >}}

This is a simple transponder that can be used in any aircraft. For an example, it is currently used by the AT 802 in the simulation.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
<DECAL_POTENTIOMETER>7</DECAL_POTENTIOMETER>
```


-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `DECAL_POTENTIOMETER`: Contains the index of the potentiometer to use for the brightness of the emissive component of the decals.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file, Generic/Transponders/AS330/AS330.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default.


{{< /table-images >}}


### Asobo_Turn_Coordinator_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Turn_Coordinator_01.png" alt="Asobo_Turn_Coordinator_01" width="10%" >}}

This is a generic analogue turn coordinator. For an example, it is currently used by the C172 Classic or the Skyship in the simulation. This SimAttachment is "plug and play" and does not require any additional setup.

{{< /table-images >}}


### Asobo_Turn_Coordinator_02

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_Turn_Coordinator_02.png" alt="Asobo_Turn_Coordinator_02" width="10%" >}}

This is a generic analogue turn coordinator. This gauge is not currently used by any default aircraft int he simulation. This SimAttachment is "plug and play" and does not require any additional setup.

{{< /table-images >}}


### Asobo_VoltAmps_Indicator

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_VoltAmps_Indicator.png" alt="Asobo_VoltAmps_Indicator" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_VSI_01

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_VSI_01.png" alt="Asobo_VSI_01" width="10%" >}}

This is a generic analogue vertical speed indicator. For an example, it is currently used by the E330 in the simulation. This SimAttachment is "plug and play" and does not require any additional setup.

{{< /table-images >}}


### Asobo_VSI_02

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_VSI_02.png" alt="Asobo_VSI_02" width="10%" >}}

This is a generic analogue vertical speed indicator. This is currently not used by any of the default aircraft in the simulation. This SimAttachment is "plug and play" and does not require any additional setup.

{{< /table-images >}}


### Asobo_VSI_03

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_VSI_03.png" alt="Asobo_VSI_03" width="10%" >}}

This is a generic analogue vertical speed indicator. This is currently not used by any of the default aircraft in the simulation. This SimAttachment is "plug and play" and does not require any additional setup.

{{< /table-images >}}


### Asobo_VSI_9

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_VSI_9.png" alt="Asobo_VSI_02" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_VSI_10

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_VSI_10.png" alt="Asobo_VSI_03" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### Asobo_VSI_AS8

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/Asobo_VSI_AS8.png" alt="Asobo_VSI_03" width="10%" >}}

Coming Soon.

{{< /table-images >}}


### WorkingTitle_FMS_Universal

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/workingtitle_fms_universal.png" alt="WorkingTitle_FMS_Universal" width="10%" >}}

This is a Universal UNS-1Lw, that can be used in any aircraft.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
<INSTRUMENT_ID>1</INSTRUMENT_ID>
```


-   `INSTRUMENT_ID`: Contains the index of this unit, and should be unique among all `WorkingTitle_FMS_Universal` attachments in the plane. It must also match the `VCockpit01_htmlgauge00_params` parameters.
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the instrument is powered. The name of the circuit can be used if using the `'Name'_n` syntax.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file,NavSystems/WTUns1v2/WTUns1.html`: This should be left as-is to use the instrument shipped and maintained with the sim.
-   `VCockpit01_htmlgauge00_params,?Index=1`: This is set to `?Index=1` by default and will require the following parameter definition in the [attached_objects.cfg](../../../../cfg-files/attached_objects.cfg/) (see [VCockpit Parameters](#vcockpit-parameters), above, for more information).
    -   `Index` - Contains the index of this unit, and should be unique among all `WorkingTitle_FMS_Universal` attachments in the plane. It must also match the `INSTRUMENT_ID` behavior parameter mentioned above.


For more information and additional setup details please see the following page on the MSFS Avionics Framework website:

-   [UNS](https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/uns/overview)


{{< /table-images >}}


### WorkingTitle_IFD540

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/WorkingTitle_IFD540.png" alt="WorkingTitle_IFD540" width="10%" >}}

This is an Avidyne IFD540 GPS navigator unit, which can be used in any aircraft.

Expected behavior parameters and their default values:

``` xml
<INSTRUMENT_ID>1</INSTRUMENT_ID>
<CIRCUIT_ID>1</CIRCUIT_ID>
```


-   `INSTRUMENT_ID`: Contains the index of this unit, and should be unique among all IFD instruments in the aircraft. It must also match the `VCockpit01_htmlgauge00_params` parameters (see below).
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file,NavSystems/WTIFD/IFD.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default but will require the following parameter definition in the [attached_objects.cfg](../../../../cfg-files/attached_objects.cfg/).
    -   `Index` - Contains the index of this unit, and should be unique among all IFD instruments in the plane. It must also match the `INSTRUMENT_ID` behavior parameter mentioned above.
    -   `IfdType` - Contains the IFD model, and should always be "IFD540".


For more information and additional setup details please see the following page on the MSFS Avionics Framework website:

-   [IFD](https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/ifd/overview)


{{< /table-images >}}


### WorkingTitle_IFD550

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/WorkingTitle_IFD550.png" alt="WorkingTitle_IFD550" width="10%" >}}

This is an Avidyne IFD550 GPS navigator unit with an artificial horizon and synthetic vision, that can be used in any aircraft.

Expected behavior parameters and their default values:

``` xml
<INSTRUMENT_ID>1</INSTRUMENT_ID>
<CIRCUIT_ID>1</CIRCUIT_ID>
```


-   `INSTRUMENT_ID`: Contains the index of this unit, and should be unique among all IFD instruments in the aircraft. It must also match the `VCockpit01_htmlgauge00_params` parameters (see below).
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the panel is powered. The name of the circuit can be used if using the `'Name'_n` syntax.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file,NavSystems/WTIFD/IFD.html`
-   `VCockpit01_htmlgauge00_params`: This is empty by default but will require the following parameter definition in the [attached_objects.cfg](../../../../cfg-files/attached_objects.cfg/) (see [VCockpit Parameters](#vcockpit-parameters), above, for more information).
    -   `Index` - Sets the NAV channel for the JavaScript side of the panel.
    -   `IfdType` - Contains the IFD model, and should always be "IFD550".


For more information and additional setup details please see the following page on the MSFS Avionics Framework website:

-   [IFD](https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/ifd/overview)


{{< /table-images >}}


### WorkingTitle_INS_CIVA

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/workingtitle_ins_civa.png" alt="WorkingTitle_INS_CIVA" width="10%" >}}

This is a Delco Electronics Carousel IV-A INS control/display unit (CDU), that can be used in any aircraft alongside the `WorkingTitle_INS_MSU` attachment.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
<INSTRUMENT_ID>1</INSTRUMENT_ID>
<LIGHT_PANEL_INDEX>1</LIGHT_PANEL_INDEX>
```


-   `INSTRUMENT_ID`: Contains the index of this unit, and should be unique among all `WorkingTitle_INS_CIVA` attachments in the plane. It must also match the `VCockpit01_htmlgauge00_params` parameters. It should match a paired `WorkingTitle_INS_MSU` attachment's index.
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the instrument is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `LIGHT_PANEL_INDEX`: Contains the index of the panel light circuit to use to control the light intensity of the text decals and the numberpad. The index is the nth (starting from `1`) circuit of type `CIRCUIT_LIGHT_PANEL` defined in your `systems.cfg`.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file,NavSystems/WTCIVA/WTCIVA.html`: This should be left as-is to use the instrument shipped and maintained with the sim.
-   `VCockpit01_htmlgauge00_params,?Index=1`: This is set to `?Index=1` by default and will require the following parameter definition in the [attached_objects.cfg](../../../../cfg-files/attached_objects.cfg/) (see [VCockpit Parameters](#vcockpit-parameters), above, for more information).
    -   `Index` - Contains the index of this unit, and should be unique among all `WorkingTitle_INS_CIVA` attachments in the plane. It must also match the `INSTRUMENT_ID` behavior parameter mentioned above.


For more information and additional setup details please see the following page on the MSFS Avionics Framework website:

{{% tagged "toreview" %}}
-   [CIVA](https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/civa/overview)
{{% /tagged %}}

{{< /table-images >}}

### WorkingTitle_INS_MSU

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/workingtitle_ins_msu.png" alt="WorkingTitle_INS_MSU" width="10%" >}}

This is a Delco Electronics Carousel IV-A INS mode selector unit (MSU), that can be used in any aircraft alongside the `WorkingTitle_INS_CIVA` attachment.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
<INSTRUMENT_ID>1</INSTRUMENT_ID>
<LIGHT_PANEL_INDEX>1</LIGHT_PANEL_INDEX>
```


-   `INSTRUMENT_ID`: Contains the index of this unit, and should be unique among all `WorkingTitle_INS_MSU` attachments in the plane. It should match a paired `WorkingTitle_INS_CIVA` (CDU) attachment's index.
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the instrument is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `LIGHT_PANEL_INDEX`: Contains the index of the panel light circuit to use to control the light intensity of the text decals and the numberpad. The index is the nth (starting from `1`) circuit of type `CIRCUIT_LIGHT_PANEL` defined in your `systems.cfg`.


For more information and additional setup details please see the following page on the MSFS Avionics Framework website:

{{% tagged "toreview" %}}
-   [CIVA](https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/civa/overview)
{{% /tagged %}}

{{< /table-images >}}

### WorkingTitle_RDR_Controls

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/workingtitle_rdr_controls.png" alt="WorkingTitle_RDR_Controls" width="10%" >}}

This is a Bendix RDR-1 Weather Radar control panel, that can be used in any aircraft alongside the `WorkingTitle_RDR_Panel` attachment.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
<INSTRUMENT_ID>1</INSTRUMENT_ID>
<LIGHT_PANEL_INDEX>1</LIGHT_PANEL_INDEX>
```


-   `INSTRUMENT_ID`: Contains the index of this unit, and should be unique among all `WorkingTitle_RDR_Controls` attachments in the plane. It must also match a paired `WorkingTitle_RDR_Panel` attachment's `INSTRUMENT_ID`.
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the instrument is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `LIGHT_PANEL_INDEX`: Contains the index of the panel light circuit to use to control the light intensity of the text decals and markings. The index is the nth (starting from `1`) circuit of type `CIRCUIT_LIGHT_PANEL` defined in your `systems.cfg`.


For more information and additional setup details please see the following page on the MSFS Avionics Framework website:

{{% tagged "toreview" %}}
-   [RDR](https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/rdr/overview)
{{% /tagged %}}

{{< /table-images >}}

### WorkingTitle_RDR_Panel

{{< table-images src="images/5_Content_Config/Instruments/attachment_icons/workingtitle_rdr_panel.png" alt="WorkingTitle_RDR_Panel" width="10%" >}}

This is a Bendix RDR-1 Weather Radar display panel, that can be used in any aircraft alongside the `WorkingTitle_RDR_Controls` attachment.

Expected behavior parameters and their default values:

``` xml
<CIRCUIT_ID>1</CIRCUIT_ID>
<INSTRUMENT_ID>1</INSTRUMENT_ID>
<LIGHT_PANEL_INDEX>1</LIGHT_PANEL_INDEX>
```


-   `INSTRUMENT_ID`: Contains the index of this unit, and should be unique among all `WorkingTitle_RDR_Panel` attachments in the plane. It must also match the `VCockpit01_htmlgauge00_params` parameters. It should match a paired `WorkingTitle_RDR_Controls` attachment's index.
-   `CIRCUIT_ID`: Contains the index of the circuit to use to verify that the instrument is powered. The name of the circuit can be used if using the `'Name'_n` syntax.
-   `LIGHT_PANEL_INDEX`: Contains the index of the panel light circuit to use to control the light intensity of the text decals and markings. The index is the nth (starting from `1`) circuit of type `CIRCUIT_LIGHT_PANEL` defined in your `systems.cfg`.


The supported VCockpit parameters are the standard ones:

-   `VCockpit01_htmlgauge00_file,WTRDR1/WTRDR1.html`: This should be left as-is to use the instrument shipped and maintained with the sim.
-   `VCockpit01_htmlgauge00_params,?Index=1`: This is set to `?Index=1` by default and will require the following parameter definition in the [attached_objects.cfg](../../../../cfg-files/attached_objects.cfg/) (see [VCockpit Parameters](#vcockpit-parameters), above, for more information).
    -   `Index` - Contains the index of this unit, and should be unique among all `WorkingTitle_RDR_Panel` attachments in the plane. It must also match the `INSTRUMENT_ID` behavior parameter mentioned above.


For more information and additional setup details please see the following page on the MSFS Avionics Framework website:

{{% tagged "toreview" %}}
-   [RDR](https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/rdr/overview)
{{% /tagged %}}


{{< /table-images >}}