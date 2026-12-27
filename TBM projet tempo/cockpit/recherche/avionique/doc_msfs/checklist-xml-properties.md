# Checklist XML Properties<no value>
The `<checklist_filename>.xml` file goes in a `Checklist` folder and should be formatted as follows:

``` xml
<?xml version="1.0" encoding="UTF-8"?>
<SimBase.Document Type="Checklist" version="1,0">
    <Checklist.Checklist>
        <!-- LIBRARY INCLUDES HERE -->
        <Step ChecklistStepId="<ID>">
            <Page SubjectTT="<PAGE_TITLE>">
                <!-- CHECKPOINTS OR BLOCKS HERE -->
            </Page>
        </Step>
        <!-- FURTHER STEPS HERE -->
    </Checklist.Checklist>
</SimBase.Document>
```

Here you *must* include the [`<SimBase.Document>`](#checklistchecklist) element (where the `type` attribute should be "Checklist"), as well as the [`<Checklist.Checklist>`](#checklistchecklist) element, which acts as a container for the checklist itself. The rest of the XML is comprised of the elements listed on this page.

You can find examples of the layout for the checklist and checkpoint library XML here:

-   [Checklist Examples](../checklist-examples/)


You can find a information on how checklists work, how they should be designed, and also a tutorial on creating a simple checklist, from the following links:

-   [Checklist Best Practices](../checklist-best-practices/)

-   [Checklist Flow](../checklist-flow/)

-   [Creating A Checklist](../creating-a-checklist/)


Finally, there are additional XML elements and attributes that are common to all SimObject XML files which can be used in the checklist XML. These are all related to the modular SimObject [Merge Process](../../../modular-simobject-merging/), and can be ignored if the SimObject is not modular. You can find these elements and attributes here:

-   [Modular SimObject XML Properties](../../../modular-simobject-xml-properties/)


#### Checkpoint Libraries

Checklist data can be separated into several files, in [`*.xml`](../../../../../devmode/editors/project-editor/file-formats/xml-files/) format. The files are located in a **/Checklist** folder, inside the aircraft *common* folder, or a folder associated with an *attachment* or *preset*.

As similar checkpoints can be found in various aircraft checklists, there is a way to reference shared checkpoint definitions using a **checkpoint library** XML file. These files can be created to define any number of checkpoints as long as each of these checkpoints have a **unique ID** attribute, which can be called from regular checklist files. Once a checkpoint library has been created, an aircraft checklist file can include the file by specifying it's path. Then, checkpoints can be defined by simply supplying a **Reference ID**, containing the ID of a checkpoint from the previously created library.

If you are creating a checkpoint library then it should have the following formatting:

``` xml
<?xml version="1.0" encoding="UTF-8"?>
<SimBase.Document Type="CheckpointLibrary" version="1,0">
    <Checklist.CheckpointLibrary>
        <!-- CHECKPOINTS HERE -->
    </Checklist.CheckpointLibrary>
</SimBase.Document>
```

As with checklists, you *must* include the `<SimBase.Document>` element (where the `type` attribute should now be "**CheckpointLibrary**"), as well as the [`<Checklist.CheckpointLibrary>`](#checklistcheckpointlibrary) element, which acts as a container for the checkpoints themselves. The rest of the XML is comprised of the elements listed on this page.

It is worth noting that there is a *default* checkpoint library called `Asobo_DefaultCheckpointLibrary.xml` included as part of the simulation SDK which you can access in your own projects.


### &lt;Checklist.Checklist&gt;

This element is a container element for all the checklist details. This element can contain the following sub-elements:

-   [`<IncludeCheckpointLibrary />`](#includecheckpointlibrary-)

-   [`<IncludeChecklist />`](#includechecklist-)

-   [`<Step>`](#step)


This element has the following attribute:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="Type" />}}`Type` | Type of the xml file, in this case "Checklist" | String | Yes |

{{< /table-wrapper >}}


### &lt;Checklist.CheckpointLibrary&gt;

This element is a container element for all the checkpoints in a shared checklist library. This element can contain the [`<Checkpoint>`](#checkpoint) sub-element, and has no attributes.


### &lt;IncludeCheckpointLibrary /&gt;

This sub-element can be added to a [`<Checklist.Checklist>`](#checklistchecklist) to point the checklist to a relevant shared checkpoint library. This is a self-closing element that takes one attribute:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="FileName-IncludeCheckpointLibrary" />}}`FileName` | Path to an `*.xml` file for a checkpoint library. | String | Yes |

{{< /table-wrapper >}}

Note that you can also link here to a default Checkpoint library that is part of the simulation installation. For more information please see here: [Checkpoint Libraries](#checkpoint-libraries)


### &lt;IncludeChecklist /&gt;

This sub-element can be added to a [`<Checklist.Checklist>`](#checklistchecklist) to point the checklist to another checklist in the package to be "merged" with the one being defined. This is a self-closing element that takes one attribute:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="FileName-IncludeChecklist" />}}`FileName` | Path to an `*.xml` file for a checklist. | String | Yes |

{{< /table-wrapper >}}


### &lt;Step&gt;

This sub-element can be added to a [`<Checklist.Checklist>`](#checklistchecklist) and acts as a container element used to group one or several pages by logical steps. The element can contain [`<Page>`](#page) sub-elements, and takes one attribute:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="ChecklistStepId" />}}`ChecklistStepId` | A key used to reference the step by a mission or activity. Must be one of the given enum strings. | Enum: {{< params/smallfont-list >}}"PREFLIGHT_GATE"<span></span>"PREFLIGHT_PUSHBACK"<span></span>"PREFLIGHT_TAXI_OUT"<span></span>"FLIGHT_RUNWAY"<span></span>"FLIGHT_TAKEOFF"<span></span>"FLIGHT_CLIMB"<span></span>"FLIGHT_CRUISE"<span></span>"FLIGHT_DESCENT"<span></span>"LANDING_APPROACH"<span></span>"LANDING_APPROACH_VFR"<span></span>"LANDING_APPROACH_IFR"<span></span>"LANDING_FINAL"<span></span>"LANDING_TOUCHDOWN"<span></span>"LANDING_GROUNDROLL"<span></span>"LANDING_TAXI_IN"<span></span>"LANDING_GATE"<span></span>{{< /params/smallfont-list >}} | Yes |

{{< /table-wrapper >}}

The pages that are included in the steps below will appear in the **Preflight** section in the {{< glossterm >}}efb{{< /glossterm >}} display:

-   PREFLIGHT_GATE

-   PREFLIGHT_PUSHBACK

-   PREFLIGHT_TAXI_OUT


The pages that are included in the steps below will appear in the **Inflight** section in the {{< glossterm >}}efb{{< /glossterm >}} display:

-   FLIGHT_RUNWAY

-   FLIGHT_TAKEOFF

-   FLIGHT_CLIMB

-   FLIGHT_CRUISE

-   FLIGHT_DESCENT

-   LANDING_APPROACH

-   LANDING_APPROACH_VFR

-   LANDING_APPROACH_IFR

-   LANDING_FINAL

-   LANDING_TOUCHDOWN


The pages that are included in the steps below will appear in the **Postflight** section in the {{< glossterm >}}efb{{< /glossterm >}} display:

-   LANDING_GROUNDROLL

-   LANDING_TAXI_IN

-   LANDING_GATE


### &lt;Page&gt;

This sub-element is added to the [`<Step>`](#step) element as a container to hold a list of checkpoints, which will be displayed in the Microsoft Flight Simulator 2024 {{< glossterm >}}efb{{< /glossterm >}} with a title. It is basically used to group one or several checkpoints in a single page of the checklist. The element can contain the following sub-elements:

-   [`<Checkpoint>`](#checkpoint)

-   [`<Block>`](#block)


This element has the following attribute:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="SubjectTT-Page" />}}`SubjectTT` | A translation key to the page title. See [Localization](../../../../localization/loc-files-localization/) for more details. | String | Yes |
| {{< anchor id="index-Page" />}}`Index` | String used to give an extra identification parameter under certain circumstances in relation to the modular aircraft architecture. See here for more information: [Using Index](../checklist-examples/#using-indices) | String | No |

{{< /table-wrapper >}}

{{< callout context="note" title="NOTE" icon="outline/bulb" >}}

A `<Page>` must contain at least one [`<Checkpoint>`](#checkpoint), or [`<Block>`](#block) containing at least one [`<Checkpoint>`](#checkpoint). Order between checkpoints that are direct elements of the page, and blocks of checkpoints, is important.

{{< /callout >}}


### &lt;Block&gt;

This sub-element is added to the [`<Page>`](#page) element as a container for a block of checkpoints, with a title, and possibly a condition. The element can contain the following sub-elements:

-   `<Block>` - note that in the context of the default Aircraft Application in the {{< glossterm >}}efb{{< /glossterm >}}, only *one* block can be nested inside another block, but the code supports the nesting of multiple blocks up to any depth. However this will require a custom EFB application to be visible.

-   [`<BlockCondition>`](#blockcondition)

-   [`<Checkpoint>`](#checkpoint)


This element has the following attribute:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="SubjectTT-Block" />}}`SubjectTT` | A translation key to the block title. See [Localization](../../../../localization/loc-files-localization/) for more details. | String | Yes |
| {{< anchor id="LinkId" />}}`LinkId` | This is used to link blocks that should be considered as *exclusive* to each other. Any numerical value can be used to set the proper exclusive relationship. If not used then the block is a "standard" block with no explicit exclusivity setting. | Integer | No |
| {{< anchor id="Facultative" />}}`Facultative` | A boolean used to configure the type of block. When set to TRUE (1), the block is considered as "facultative" which means that it will not be visible by default in the checklist, and the user needs to click on the Setting button and enable an option so they are visible in the page.<span></span>If omitted, the default value will be FALSE (0). | Boolean | No |
| {{< anchor id="index-Block" />}}`Index` | String used to give an extra identification parameter under certain circumstances in relation to the modular aircraft architecture. See here for more information: [Using Index](../checklist-examples/#using-indices) | String | No |

{{< /table-wrapper >}}

{{< callout context="note" title="NOTE" icon="outline/bulb" >}}

Order between each element, whether [`<Checkpoint>`](#checkpoint) or `<Block>`, is important. A block without a [`<BlockCondition>`](#blockcondition) will always be evaluated.

{{< /callout >}}


#### &lt;BlockCondition&gt;

{{< callout context="caution" title="IMPORTANT!" icon="outline/alert-triangle" >}}

In the context of the default Aircraft Application in the {{< glossterm >}}efb{{< /glossterm >}}, this element is **not** used, however it is supported in the code, and it can be used in a custom EFB application.

{{< /callout >}}

This element is a container element with a condition to execute the block's checkpoints. In non-**Manual** mode, these checkpoints will be skipped if the condition is FALSE when their evaluation starts. The element has no attributes and can contain the following sub-elements:

-   [`<Val />`](#val-)

-   [`<Operator>`](#operator)


### &lt;Checkpoint&gt;

A checkpoint element is a single item from a checklist and there can be multiple of them in each [`<Page>`](#page), [`<Block>`](#block) or [`<Checklist.CheckpointLibrary>`](#checklistcheckpointlibrary). This element can contain the following sub-elements:

-   [`<CheckpointDesc />`](#checkpointdesc-)

-   [`<Clue />`](#clue-)

-   [`<Instrument />`](#instrument-)

-   [`<ForceCamera />`](#forcecamera-)

-   [`<Sequence>`](#sequence)

-   [`<Test>`](#test)

-   [`<Action />`](#action-)

-   [`<SetTemplateValue>`](#settemplatevalue)

-   [`<SetTemplateAction>`](#settemplateaction)

-   [`<Feedback>`](#feedback)


The `<Checkpoint>` element has the following attributes:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="ReferenceId" />}}`ReferenceId` | The ID of a checkpoint from a loaded Library. This is used to load a shared checkpoint for an aircraft checklist. | String | No |
| {{< anchor id="Id-Checkpoint" />}}`Id` | The ID of a checkpoint in a Library. This is set in Library files, and used as a reference in aircraft checklist files. | String | No |
| {{< anchor id="LevelOfDetail" />}}`LevelOfDetail` | This attribute is used to set the filter-level for the checkpoint in the {{< glossterm >}}efb{{< /glossterm >}} display. The checkpoint will only be displayed when the Level Of Detail setting matches that of this attribute.<span></span>If not included in the element, the level of detail will default to "STANDARD". | Enum: {{< params/smallfont-list >}}"STANDARD"<span></span>"ADVANCED"<span></span>"PRO"<span></span>{{< /params/smallfont-list >}}<span></span>**Note**: "PRO" matches the "EXPERT" setting in the {{< glossterm >}}efb{{< /glossterm >}} | No |
| {{< anchor id="index-Checkpoint" />}}`Index` | String used to give an extra identification parameter under certain circumstances in relation to the modular aircraft architecture. See here for more information: [Using Index](../checklist-examples/#using-indices) | String | No |

{{< /table-wrapper >}}

{{< callout context="note" title="NOTE" icon="outline/bulb" >}}

Only **one** [`<Sequence>`](#sequence) or [`<Test>`](#test) should be defined per `<Checkpoint>`. If both are defined, one of them will be ignored. If neither is defined, the checkpoint will be automatically validated in all modes **except** Manual.

{{< /callout >}}

{{< callout context="note" title="NOTE" icon="outline/bulb" >}}

All elements except [`<CheckpointDesc>`](#checkpointdesc-) and [`<Clue>`](#clue-) are ignored while in Manual mode.

{{< /callout >}}


### &lt;Clue /&gt;

This self-closing sub-element of the [`<Checkpoint>`](#checkpoint) element is for the text to be displayed in the interface while a checkpoint is selected. It can take the following attribute:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="Name-Clue" />}}`Name` | A translation key to the clue text. See [Localization](../../../../localization/loc-files-localization/) for more details. | String | Yes |
| {{< anchor id="IsOptional" />}}`IsOptional` | When set to "True" the clue is considered as *optional* and certain simulation setting will hide it. If set to "False" or omitted, then the clue will not be optional and will always be shown. | Boolean | No |

{{< /table-wrapper >}}


### &lt;Instrument /&gt;

This self-closing sub-element provides a reference to an instrument associated with a test, and the instrument can be highlighted in-game. This element can be used in the [`<Checkpoint>`](#checkpoint), [`<Sequence>`](#sequence) and [`<Test>`](#test) elements, can have an [`<OnlyIf>`](#onlyif) sub-element, and has the following attribute:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="Id-Instrument" />}}`Id` | The [`<PartID>`](../../../../models/modelbehaviors/general-template-xml-properties/#partid) of an instrument, as defined in the [`<Component>`](../../../../models/modelbehaviors/general-template-xml-properties/#component) element of the [`[model].xml`](../../../../models/model-xml-properties/) of the corresponding aircraft. | Float | Yes |

{{< /table-wrapper >}}

Instruments for an aircraft are defined in an [`*.xml`](../../../../../devmode/editors/project-editor/file-formats/xml-files/) file describing the interior of the 3D model. In this file, `<Behaviors>` are defined and use `Components` associated with parts of the model that can have a `PartID` defined. This `PartID` can then be used as a reference in a `<Checkpoint>` to highlight said instrument. A `Component` with a `PartID` should also have a `CameraTitle` and a `Node` to be able to properly highlight the instrument, and to change the camera to be able to see the instrument more easily. See the section about [Model Behaviors](../../../../models/modelbehaviors/model-behaviors/) for more details.


### &lt;ForceCamera /&gt;

This self-closing sub-element is used to specify a camera to be used when highlighting instruments. It's generally considered good practice to put `<ForceCamera />` in a checklist file, rather than in a library. Note that this element may also have the child element [`<OnlyIf>`](#onlyif).

This element is a sub-element of [`<Checkpoint>`](#checkpoint) and has the following attribute:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="Name-ForceCamera" />}}`Name` | Name of the camera to be used in this checkpoint, regardless of instruments camera, when highlighting instruments. The name of the camera correspond to the "Title" as defined in the [`[CAMERADEFINITION.N]`](../../../../cfg-files/cameras.cfg/#cameradefinitionn) parts of the [`cameras.cfg`](../../../../cameras/cameras/) file. | String | Yes |

{{< /table-wrapper >}}


### &lt;CheckpointDesc /&gt;

This self-closing element is the text description of the checkpoint which will be displayed in the Microsoft Flight Simulator 2024 {{< glossterm >}}efb{{< /glossterm >}}. It has the following attributes:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="SubjectTT-CheckpointDesc" />}}`SubjectTT` | A translation key to the checkpoint subject. See [Localization](../../../../localization/loc-files-localization/) for more details. | String | Yes |
| {{< anchor id="ExpectationTT" />}}`ExpectationTT` | A translation key to the checkpoint expected action or state. See [Localization](../../../../localization/loc-files-localization/) for more details. | String | Yes |

{{< /table-wrapper >}}


### &lt;Sequence&gt;

This element is for listing a sequence of tests that are required to validate the checkpoint. The element can contain the following sub-elements:

-   `<Sequence>`
-   [`<Test>`](#test)

-   [`<Once>`](#once)

-   [`<Duration />`](#duration-)

-   [`<Instrument />`](#instrument-)

-   [`<Action />`](#action-)


The element has the following attribute:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="SeqType" />}}`SeqType` | The type of sequence to be used. | Enum: {{< params/smallfont-list >}}**Ordered** - Every test and sequence element of this sequence is ordered as in the XML. Whenever the sequence is evaluated, each of those element is evaluated in order, from the first one up until an element that is evaluated to FALSE. Any later element is thus not evaluated during this frame, and their actions will not be executed. The next frame evaluation will start over from the first element.<span></span>**Parallel** - Whenever the sequence is evaluated, every test and sequence element of this sequence is evaluated (in order of their XML order) during the same frame.<span></span>**Unordered** - Without *Copilot* mode, the evaluation of this sequence works exactly as the Parallel one: every element is evaluated. However, in *Copilot* mode, the evaluation will follow the Ordered `SeqType`. This difference is important to avoid a copilot doing everything (especially actions) at the same time, while still permitting the user without Copilot mode to complete this sequence in any order.<span></span>{{< /params/smallfont-list >}} | Yes |

{{< /table-wrapper >}}


{{< callout context="note" title="NOTE" icon="outline/bulb" >}}

"Frame", as used in the descriptions above, refers to a portion of time during which some computations are done by the simulator, such as the evaluation of various tests and sequences. Usually, one second is composed of at least 30 consecutive frames. Actions and test evaluations can be executed at most once per frame.

{{< /callout >}}


### &lt;Test&gt;

This is a container element that contains the logic for a single test to perform. It has no attributes and can contain the following sub-elements:

-   [`<TestValue>`](#testvalue)

-   [`<Action />`](#action-)

-   [`<Once>`](#once)

-   [`<Duration />`](#duration-)

-   [`<Instrument />`](#instrument-)


{{< callout context="note" title="NOTE" icon="outline/bulb" >}}

If no `<TestValue>` is defined, this test will be automatically validated in all modes except **Manual**.

{{< /callout >}}


### &lt;TestValue&gt;

This container element is for a value computation that needs to evaluate to TRUE for the test to be validated. It has no attributes and *must* contain either the [`<Val />`](#val-) or [`<Operator>`](#operator) sub-elements.


### &lt;Val /&gt;

This self-closing element is for a value that will be read as a **boolean**, meaning 0 is FALSE and non-zero is TRUE. This element is used by the following elements:

-   [`<Operator>`](#operator)

-   [`<BlockCondition>`](#blockcondition)

-   [`<TestValue>`](#testvalue)

-   [`<SetTemplateValue>`](#settemplatevalue)

-   [`<SetTemplateAction>`](#settemplateaction)

-   [`<Action />`](#action-)

-   [`<OnlyIf>`](#onlyif)


It is important to note that the `<Val />` element *should only ever have ONE of the following attributes* (with the exception of `SimVarName`, which should always be accompanied by the `Units` attribute):

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="Value-Val" />}}`Value` | Constant value. | Float | No |
| {{< anchor id="SimVarName-Val" />}}`SimVarName` | Simulation Variable name, as defined here. Must be defined with units. | String | No |
| {{< anchor id="Units-Val" />}}`Units` | Units name, as defined here. Must be defined with `SimVarName`. | String | No |
| {{< anchor id="Code-Val" />}}`Code` | Allows for more complex evaluation. | String | No |
| {{< anchor id="ReadVar" />}}`ReadVar` | Read the value previously stored in the checklist-specific variable with this name (see the [Variable Notes](#variable-notes) section at the bottom of this page). | String | No |
| {{< anchor id="ATCState" />}}`ATCState` | Name of an ATC State. Used for comparison with an `ATCParam` State. | String | No |
| {{< anchor id="ATCParam" />}}`ATCParam` | Get the current ATC State or the last ATC message ID. Used for comparison with an `<ATCState>` value, or a constant integer value. | Enum: {{< params/smallfont-list >}}State<span></span>LastMessageId<span></span>{{< /params/smallfont-list >}} | No |
| {{< anchor id="UseTemplateValue" />}}`UseTemplateValue` | Replace this value by the value defined by the [`<SetTemplateValue>`](#settemplatevalue) with the same ID in this checkpoint. | String | No |

{{< /table-wrapper >}}


### &lt;Operator&gt;

This element is used to define an operation that will be evaluated using one or several values as set using the [`<Val />`](#val-) sub-element. This element is used by the following elements:

-   [`<Checkpoint>`](#checkpoint)

-   [`<BlockCondition>`](#blockcondition)

-   [`<TestValue>`](#testvalue)

-   [`<SetTemplateValue>`](#settemplatevalue)

-   [`<SetTemplateAction>`](#settemplateaction)

-   [`<Action />`](#action-)

-   [`<OnlyIf>`](#onlyif)


It has the following attributes:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="OpType" />}}`OpType` | The type of operator to use. | Enum: {{< params/smallfont-list >}}**EQUAL** - Returns true (1) if both values are equal, false (0) otherwise. If a `Tolerance` is defined, returns true if `abs(v1-v2) <= Tolerance`, instead.<span></span>**LESS** - Returns true (1) if first value is (strictly) less than second value, false (0) otherwise.<span></span>**GREATER** - Returns true (1) if first value is (strictly) greater than second value, false (0) otherwise.<span></span>**LESS_OR_EQUAL** - Returns true (1) if first value is less than or equal to second value, false (0) otherwise.<span></span>**GREATER_OR_EQUAL** - Returns true (1) if first value is greater than or equal to second value, false (0) otherwise.<span></span>**BETWEEN** - Returns true (1) if first value is greater than or equal to second value and less than or equal to third value, false (0) otherwise.<span></span>**NOT** - Returns true (1) is value is false (0), and returns false (0) otherwise.<span></span>**AND** - Returns true (1) if both values are true (non-zero), false (0) otherwise.<span></span>**OR** - Returns true (1) if at least one of the two values is true (non-zero), false (0) otherwise.<span></span>**PLUS** - Returns the sum of the two values.<span></span>**MINUS** - Returns the first value minus the second value.<span></span>**MULTIPLY** - Returns the product of the two values.<span></span>**DIVIDE** - Returns the first value divided by the second value.<span></span>{{< /params/smallfont-list >}} | Yes |
| {{< anchor id="Tolerance" />}}`Tolerance` | Numerical tolerance only used for the **Equal** `OpType`. The comparison will then be "Is the difference between the values less than or equal to tolerance?". | Float | No |

{{< /table-wrapper >}}

{{< callout context="note" title="NOTE" icon="outline/bulb" >}}

All `OpType`s require two `<Val />` definitions, **except** `Between` - which requires 3 - and `Not` - which requires only 1.

{{< /callout >}}


### &lt;Once&gt;

This is a container element for a simple Boolean value, either `True` or `False`, and can be used in the following elements:

-   [`<Sequence>`](#sequence)

-   [`<Test>`](#test)


For example:

``` xml
<Once>True</Once>
<!-- OR -->
<Once>False</Once>
```

If, during its evaluation, a test or sequence with a `<Once>` is validated to `True` - including its possible duration - then it will remain validated until "Reset", and will never be evaluated again. This means actions within this test or sequence will not be executed later either.


### &lt;Duration /&gt;

This self-closing element sets the duration during which the test `Value` needs to be True for this test to be validated. The element can be used in [`<Sequence>`](#sequence) and [`<Test>`](#test) elements, and if a `<Test>` or `<Sequence>` is validated but has a non-zero `<Duration />`, it will not be considered validated until the Duration criteria has also been validated.

The element has the following attributes:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="Value-Duration" />}}`Value` | Number of seconds. | Float | Yes |
| {{< anchor id="Cumulative" />}}`Cumulative` | Determines if the duration is accumulated on times where the test is Validated even if interrupted by some non-valid time (TRUE, 1), or if the Duration timer is reset is the test becomes non-validated (FALSE, 0). | Bool | Yes |

{{< /table-wrapper >}}


### &lt;OnlyIf&gt;

This element sets a condition that will ensure that the parent [`<Instrument />`](#instrument-) or [`<ForceCamera />`](#forcecamera-) element will trigger only if the condition is met. The condition is set using the [`<Operator>`](#operator) or [`<Val />`](#val-) sub-elements, for example:

``` xml
<ForceCamera name="PFD">
    <OnlyIf>
        <Operator OpType="NOT">
            <Val SimVarName="CIRCUIT SWITCH ON:24" Units="Boolean"/>
        </Operator>
    </OnlyIf>
</ForceCamera>
```

Note that the condition is only checked when - during the frame - the camera/highlight is triggered (e.g. when a user clicks click the "eye" button on the checklist), so it will not do things like blinking highlights if the condition in `<OnlyIf>` changes over time.


### &lt;SetTemplateValue&gt;

This sub-element defines a value that can then be used inside the checkpoint's other elements. It is mostly used to add parameters to a library checkpoint that can be overridden in a checklist checkpoint. The element is used within the [`<Checkpoint>`](#checkpoint) element and can contain [`<Operator>`](#operator) and [`<Val />`](#val-) elements. It has the following attributes:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="Id-SetTemplateValue" />}}`Id` | ID of the template value defined here, to be referenced by `UseTemplateValue`.<span></span><span></span>When used in a checklist checkpoint referencing (with `ReferenceId`) a library checkpoint, this ID must correspond to one of the template value IDs defined in the library checkpoint | String | Yes |
| {{< anchor id="Value-SetTemplateValue" />}}`Value` | Defines a constant value. If defined, this `SetTemplateValue`'s elements will be ignored. | Float | No |

{{< /table-wrapper >}}

Note that this element can also be used as a self-closing element with no sub-elements when a `value` attribute is given.


### &lt;Action /&gt;

This is a self-closing element for the actions that are to be executed during evaluation of the [`<Sequence>`](#sequence), [`<Test>`](#test), or [`<Checkpoint>`](#checkpoint) parent element, depending on various conditions. The element has the following attributes:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="Copilot-Action" />}}`Copilot` | Sets whether this action is executed only in Copilot mode (TRUE, 1) or not (FALSE, 0). | Bool | Yes |
| {{< anchor id="Condition-Action" />}}`Condition` | The condition under which to execute the action. | Enum: {{< params/smallfont-list >}}**TestValueTrue** - Only if the evaluation of testValue is currently True. If Used in a `<Sequence>`, uses the value of all sub-tests as a TestValue.<span></span>**TestValueFalse** - Only if the evaluation of testValue is currently False. If Used in a `<Sequence>`, uses the value of all sub-tests as a TestValue.<span></span>**Init** - Only when the checkpoint start is being evaluated for the first time since a Reset.<span></span>**End** - Only when the checkpoint is completely validated.<span></span>**Any** - If defined in an action that is an element of `<Test>` or `<Sequence>`, executed every time the testValue is evaluated. If defined in an action that is an element of `<Checkpoint>`, executed at Init and End of said checkpoint<span></span>{{< /params/smallfont-list >}} | Yes |
| {{< anchor id="Once-Action" />}}`Once` | Sets whether this action is executed only once (TRUE, 1), or not (FALSE, 0). | Bool | Yes |
| {{< anchor id="FlowEvent-Action" />}}`FlowEvent` | FlowEvent action. | String | No |
| {{< anchor id="EventID-Action" />}}`EventID` | The event ID action (as listed here: [Event IDs](../../../../../programming-apis/key-events/key-events-index/)). | String | No |
| {{< anchor id="EventParam-Action" />}}`EventParam` | The parameter for the `EventID` (ignored if no EventID is defined). Some `EventID`s require a parameter, but not all of them. This is detailed in the [Event IDs](../../../../../programming-apis/key-events/key-events-index/) page. | Float | No |
| {{< anchor id="SpecialAction-Action" />}}`SpecialAction` | Any special action that needs to be performed. | Enum: {{< params/smallfont-list >}}**ForceValidate** - Force the Validation of this test, ignoring possible duration or testValue not valid. Mainly used for Copilot mode, to ignore an unimportant test that cannot be completed by copilot.<span></span>**WaitForUserToDoIt** - Waits until the test is validated. Mainly used for Copilot mode, to force the copilot to wait even if no Copilot action is defined (otherwise the default Copilot behavior is to force validate this test).<span></span>**WaitUntilTestValueValidated** - Waits until the test is validated. Mainly used for Copilot mode, to force the copilot to wait even if no Copilot action is defined (otherwise the default Copilot behavior is to force validate this test).<span></span>**WaitForDuration** - Once this action triggers (depending on condition), current test cannot be validated (regardless of duration or testValue) until some time has passed. Time (in seconds) must be specified in the value attribute of this action.<span></span>{{< /params/smallfont-list >}} | No |
| {{< anchor id="StoreVar-Action" />}}`StoreVar` | Store a value in a checklist-specific variable with this name (see the [Variable Notes](#variable-notes) section at the bottom of this page). | String | No |
| {{< anchor id="Value-Action" />}}`Value` | Constant value. Used either with `storeVar` or with the `specialAction WaitForDuration`. | Float | No |
| {{< anchor id="Code-Action" />}}`Code` | This attribute permits you to add in some [RPN](../../../../../programming-apis/reverse-polish-notation/) code that will be performed when the action executes. | String | No |
| {{< anchor id="UseTemplateAction-Action" />}}`UseTemplateAction` | Replace this action by the action with the same ID that has been defined by [`<SetTemplateAction>`](#settemplateaction). Other attributes and elements will be ignored. | String | No |

{{< /table-wrapper >}}

{{< callout context="note" title="NOTE" icon="outline/bulb" >}}

`WaitForUserToDoIt` and `WaitUntilTestValueValidated` work the same way (currently), but it is recommended to use the right one for clarity, because they have a different meaning. `WaitForUserToDoIt` means the user should manually do some action, and the copilot will not (or cannot) do it, and will not skip it either. `WaitUntilTestValueValidated` means the only required action is waiting; the user and copilot do not have any action to perform, and this should not be skipped either.

{{< /callout >}}

To make sure everything behaves as expected (and for organizational purposes), it is highly recommended to have only one of the following attributes per `<Action />`:

-   `UseTemplateAction`

-   `FlowEvent`

-   `EventID`

-   `SpecialAction`

-   `StoreVar`


This is never limiting, since multiple actions can always be defined in the same element parent.


### &lt;SetTemplateAction&gt;

This sub-element defines an action that can then be used inside the checkpoint's other elements. In general it is mostly used to add parameters to a library checkpoint that can be overridden in a checklist checkpoint. This sub-element can be used in [`<Checkpoint>`](#checkpoint) elements, and can contain [`<Operator>`](#operator) and [`<Val />`](#val-) elements. It has the following attributes:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="Id-SetTemplateAction" />}}`Id` | The ID of the template action defined here, to be referenced by `UseTemplateAction`.<span></span><span></span>When used in a checklist `<Checkpoint>` referencing (with `ReferenceId`) a library `checkpoint`, this ID must correspond to one of the template action IDs defined in the library `checkpoint` | String | Yes |
| {{< anchor id="Copilot-SetTemplateAction" />}}`Copilot` | Sets whether this action is executed only in Copilot mode (TRUE, 1) or not (FALSE, 0). | Bool | Yes |
| {{< anchor id="Condition-SetTemplateAction" />}}`Condition` | The condition under which to execute the action. | Enum: {{< params/smallfont-list >}}**IfTestValueTrue** - Only if the evaluation of testValue is currently True. If Used in a `<Sequence>`, uses the value of all sub-tests as a TestValue.<span></span>**IfTestValueFalse** - Only if the evaluation of testValue is currently False. If Used in a `<Sequence>`, uses the value of all sub-tests as a TestValue.<span></span>**Init** - Only when the checkpoint start is being evaluated for the first time since a Reset.<span></span>**End** - Only when the checkpoint is completely validated.<span></span>**Any** - If defined in an action that is an element of `<Test>` or `<Sequence>`, executed every time the testValue is evaluated. If defined in an action that is an element of `<Checkpoint>`, executed at Init and End of said checkpoint<span></span>{{< /params/smallfont-list >}} | Yes |
| {{< anchor id="Once-SetTemplateAction" />}}`Once` | Sets whether this action is executed only once (TRUE, 1), or not (FALSE, 0). | Bool | Yes |
| {{< anchor id="FlowEvent-SetTemplateAction" />}}`FlowEvent` | FlowEvent action. | String | No |
| {{< anchor id="EventID-SetTemplateAction" />}}`EventID` | The event ID action (as listed here: [Event IDs](../../../../../programming-apis/key-events/key-events-index/)). | String | No |
| {{< anchor id="EventParam-SetTemplateAction" />}}`EventParam` | The parameter for the `EventID` (ignored if no EventID is defined). Some `EventID`s require a parameter, but not all of them. This is detailed in the [Event IDs](../../../../../programming-apis/key-events/key-events-index/) page. | Float | No |
| {{< anchor id="SpecialAction-SetTemplateAction" />}}`SpecialAction` | Any special action that needs to be performed. | Enum: {{< params/smallfont-list >}}**ForceValidate** - Force the Validation of this test, ignoring possible duration or testValue not valid. Mainly used for Copilot mode, to ignore an unimportant test that cannot be completed by copilot.<span></span>**WaitForUserToDoIt** - Waits until the test is validated. Mainly used for Copilot mode, to force the copilot to wait even if no Copilot action is defined (otherwise the default Copilot behavior is to force validate this test).<span></span>**WaitUntilTestValueValidated** - Waits until the test is validated. Mainly used for Copilot mode, to force the copilot to wait even if no Copilot action is defined (otherwise the default Copilot behavior is to force validate this test).<span></span>**WaitForDuration** - Once this action triggers (depending on condition), current test cannot be validated (regardless of duration or testValue) until some time has passed. Time (in seconds) must be specified in the value attribute of this action.<span></span>{{< /params/smallfont-list >}} | No |
| {{< anchor id="StoreVar-SetTemplateAction" />}}`StoreVar` | Store a value in a checklist-specific variable with this name (see the [Variable Notes](#variable-notes) section at the bottom of this page). | String | No |
| {{< anchor id="Value-SetTemplateAction" />}}`Value` | Constant value. Used either with `storeVar` or with the `specialAction WaitForDuration`. | Float | No |
| {{< anchor id="Code-SetTemplateAction" />}}`Code` | This attribute permits you to add in some [RPN](../../../../../programming-apis/reverse-polish-notation/) code that will be performed when the action executes. | String | No |
| {{< anchor id="UseTemplateAction-SetTemplateAction" />}}`UseTemplateAction` | Replace this action by the action with the same ID that has been defined by `<SetTemplateAction>`. Other attributes and elements will be ignored. | String | No |

{{< /table-wrapper >}}

Similar to the [`<Action />`](#action-) element, it is recommended to have only one of the following attributes:

-   `FlowEvent`

-   `EventID`

-   `SpecialAction`

-   `StoreVar`


### &lt;Feedback&gt;

{{< callout context="caution" title="IMPORTANT!" icon="outline/alert-triangle" >}}

In the context of the default Aircraft Application in the {{< glossterm >}}efb{{< /glossterm >}}, this element is **not** used, however it is supported in the code, and it can be used in a custom EFB application.

{{< /callout >}}

This self-closing sub-element is used to set the text to be displayed in the interface while evaluating the checkpoint in non-Manual mode. This text will be displayed when the checkpoint is being evaluated in **Automatic** or **Copilot** mode. It is a sub-element of [`<Checkpoint>`](#checkpoint) and has the following attributes:

{{< table-wrapper >}}

| Attribute | Description | Type | Required |
| --- | --- | --- | :---: |
| {{< anchor id="Name-Feedback" />}}`Name` | A translation key to the feedback text. See [Localization](../../../../localization/loc-files-localization/) for more details. | String | Yes |
| {{< anchor id="DurationTimer" />}}`DurationTimer` | If set to TRUE (1), it will display the remaining total duration time in real-time, as seconds, in the text in place of a `%f`. | Bool | No |
| {{< anchor id="SimVarName-Feedback" />}}`SimVarName` | If defined, will display the value of the corresponding simvar in the text in place of a `%f`. | String | Yes |
| {{< anchor id="Units-Feedback" />}}`Units` | Units of the simVar. Must be defined if `SimVarName` is defined. | Float | Yes |

{{< /table-wrapper >}}

A `<Feedback />` element can contain *at most* one of the following (sets of) attributes:

-   `DurationTimer`

-   `SimVarName and Units`


When either is defined, if the translated text contains `%f`, it will be replaced by the corresponding value, but only the *first* time the symbols appear in the text (so only use `%f` once in any given message). You can also use `%.0f` to display 0 digits after the decimal, and similarly `%.1f` for 1 digit after the decimal, `%.2f` for two digits, etc...


### Variable Notes

The attributes `StoreVar` and `ReadVar` can be used to create variables that are specific to the checklist and let the checklist use them. These variables are destroyed whenever a checklist page is "Reset" (either by pressing the "Reset Page" button in the simulator UI, or by restarting the mission). The names you give for these variables can be any string, and all stored values are numbers. Should you require a boolean (True/False) value, this should be represented by 0 for FALSE and 1 for TRUE. Note, however, that *any non-zero number will evaluate to TRUE* when used as a boolean.

`ReadVar` can be used in a [`<Val />`](#val-) element to retrieve a previously stored variable. If the requested variable has never been stored, it will return 0 instead.

`StoreVar` can be used in an [`<Action />`](#action-) or a [`<SetTemplateAction>`](#settemplateaction) element to store a value in a variable. The corresponding action must contain *one* of the following:

-   a [`<Val />`](#val-) element

-   an [`<Operator>`](#operator) element

-   a `Value` attribute, containing a constant number


If more than one of the above elements are defined in the action, **behavior is undefined**. If none are defined, 0 will be stored by default (erasing any previous value stored in this variable).
