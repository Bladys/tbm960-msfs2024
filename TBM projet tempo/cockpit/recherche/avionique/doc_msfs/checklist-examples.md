# Checklist Examples<no value>
This section presents a couple of examples of how to correctly format Checklist and Checklist Library [`*.xml`](../../../../../devmode/editors/project-editor/file-formats/xml-files/) files. You can find more information about the different XML elements used in these examples from the following page:

-   [Checklist.xml Properties](../checklist-xml-properties/)


### Simple Checklist

The example below shows a minimal checklist with a single checkpoint:

``` xml
<?xml-model version="1.0" encoding="utf-8"?>
<SimBase.Document Type="Checklist" version="1,0">
    <Checkpoint>
        <CheckpointDesc SubjectTT="@package-name,TT:GAME.CHECKLIST_PARKING_BRAKE" ExpectationTT="@package-name,TT:GAME.CHECKLIST_SET"/>
        <Test>
            <TestValue>
                <Val SimVarName="BRAKE PARKING POSITION" Units="Boolean"/>
            </TestValue>
            <Action Copilot="True" Condition="TestValueFalse" Once="true" EventID="PARKING_BRAKES"/>
            <Instrument id="PARKING_BRAKE"/>
        </Test>
    </Checkpoint>
</SimBase.Document>
```

The above checkpoint will:

-   enable highlighting of an instrument using a visual helper.

-   validate it in **Automatic** mode as soon as the user meets the requirement. In this case the SimVar `BRAKE PARKING POSITION` must be TRUE (1) for the requirements to be fulfilled.

-   automatically be executed in Copilot mode - and *only* in this mode - if the `testValue` is FALSE (0), i.e: if the parking brake is not set. This action will only be performed once. The action sends the event of `EventID` "PARKING_BRAKES", which will activate the parking brake of the aircraft. This checkpoint will still wait until the `testValue` is TRUE (1) before being automatically validated, i.e: setting an unrelated action will cause the Copilot mode to wait until the user resolves the issue by themselves.


### Checkpoint Libraries

A checkpoint library is a file that contain one or more checkpoints that can be shared across various aircraft. Below is a minimal example of a library file containing two checkpoints - `Parking_Brake_Set` and `Brakes_Released` - that we'll then reference in the actual checklist file:

``` xml
<?xml-model version="1.0" encoding="utf-8"?>
<SimBase.Document Type="CheckpointLibrary" version="1,0">
    <Checklist.CheckpointLibrary>
        <Checkpoint Id="Parking_Brake_Set">
            <Clue name="@package-name,TT:CLUE.PARKING_BRAKE_SET"/>
            <CheckpointDesc SubjectTT="@package-name,TT:GAME.CHECKLIST_PARKING_BRAKE" ExpectationTT="@package-name,TT:GAME.CHECKLIST_SET"/>
            <Test>
                <TestValue>
                    <Val SimVarName="BRAKE PARKING POSITION" Units="Boolean"/>
                </TestValue>
                <Action Copilot="True" Condition="TestValueFalse" Once="true" EventID="PARKING_BRAKES"/>
                <Instrument Id="LANDING_GEAR_Switch_ParkingBrake"/>
            </Test>
        </Checkpoint>
        <Checkpoint Id="Brakes_Released">
            <Clue name="@package-name,TT:CLUE.BRAKES_RELEASED"/>
            <CheckpointDesc SubjectTT="@package-name,TT:GAME.CHECKLIST_BRAKES" ExpectationTT="@package-name,TT:GAME.CHECKLIST_RELEASED"/>
            <Sequence SeqType="Unordered">
                <Test>
                    <TestValue>
                        <Operator OpType="NOT">
                            <Val SimVarName="BRAKE PARKING POSITION" Units="Boolean"/>
                        </Operator>
                    </TestValue>
                    <Action Copilot="True" Condition="TestValueFalse" Once="true" EventID="PARKING_BRAKES"/>
                    <Instrument Id="LANDING_GEAR_Switch_ParkingBrake"/>
                </Test>
                <Test>
                    <Instrument Id="HANDLING_RudderPedals_Rudder"/>
                    <Instrument Id="HANDLING_RudderPedals"/>
                    <Instrument Id="HANDLING_RudderPedals1"/>
                    <Instrument Id="HANDLING_RudderPedals2"/>
                    <TestValue>
                        <Operator OpType="AND">
                            <Operator OpType="EQUAL">
                                <Val SimVarName="BRAKE LEFT POSITION" Units="percent"/>
                                <Val Value="0"/>
                            </Operator>
                            <Operator OpType="EQUAL">
                                <Val SimVarName="BRAKE RIGHT POSITION" Units="percent"/>
                                <Val Value="0"/>
                            </Operator>
                        </Operator>
                    </TestValue>
                    <Action Copilot="True" Condition="TestValueFalse" EventID="AXIS_LEFT_BRAKE_SET" EventParam="-16383"/>
                    <Action Copilot="True" Condition="TestValueFalse" EventID="AXIS_RIGHT_BRAKE_SET" EventParam="-16383"/>
                </Test>
            </Sequence>
        </Checkpoint>
    </Checklist.CheckpointLibrary>
</SimBase.Document>
```

This library file can then be accessed in the checklist file using the [`<Checklist.CheckpointLibrary>`](../checklist-xml-properties/#checklistcheckpointlibrary) element, and the checkpoint **ID** (defined using the [`<Checkpoint>`](../checklist-xml-properties/#checkpoint) element in the library file) is used to select the required checkpoints - `Parking_Brake_Set` and `Brakes_Released` - from it:

``` xml
<?xml version="1.0" encoding="Windows-1252"?>
<SimBase.Document Type="Checklist" version="1,0">
    <Checklist.Checklist>
        <IncludeCheckpointLibrary FileName="MY_AIRCRAFTCheckpointLibrary.xml"/>
        <Step ChecklistStepId="PREFLIGHT_GATE">
            <Page SubjectTT="@package-name,TT:GAME.CHECKLIST_PREFLIGHT_1_1">
                <Checkpoint ReferenceId="Parking_Brake_Set"/>
            </Page>
            <Page SubjectTT="@package-name,TT:GAME.CHECKLIST_PREFLIGHT_1_2">
                <Checkpoint>
                    <CheckpointDesc SubjectTT="@package-name,TT:GAME.CHECKLIST_NAVIGATION_LIGHTS" ExpectationTT="@package-name,TT:GAME.CHECKLIST_ON"/>
                    <Test>
                        <TestValue>
                            <Val SimVarName="LIGHT NAV" Units="Boolean"/>
                        </TestValue>
                        <Action Copilot="True" Condition="TestValueFalse" Once="true" EventID="TOGGLE_NAV_LIGHTS"/>
                        <Instrument id="LIGHT_NAV_SWITCH"/>
                    </Test>
                </Checkpoint>
            </Page>
        </Step>
        <Step ChecklistStepId="PREFLIGHT_PUSHBACK">
            <Page SubjectTT = "@package-name,TT:GAME.CHECKLIST_PUSHBACK">
                <Checkpoint ReferenceId="Brakes_Released"/>
            </Page>
        </Step>
    </Checklist.Checklist>
</SimBase.Document>
```


### Automatic Action (Copilot) Example

In this example, the two **WaitUntilTestValueValidated** [`<Action />`](../checklist-xml-properties/#action-) elements are what is most important. Without them, in Copilot mode, both Tests would be automatically skipped because they would have no Copilot Action, and they would have a `TestValue` "True" for the Sequence. This in turn means the sequence action with `Condition="TestValueFalse"` attribute would not trigger:

``` xml
<Checkpoint Id="SPEED_BRAKES_TEST">
    <CheckpointDesc SubjectTT="@package-name,TT:GAME.CHECKLIST_SPEED_BRAKES" ExpectationTT="@package-name,TT:GAME.CHECKLIST_CHECK"/>
    <Sequence SeqType="PARALLEL">
        <Test>
            <TestValue>
                <Operator OpType="EQUAL" Tolerance="2">
                    <Val Code="(A:SPOILERS LEFT POSITION, percent)"/>
                    <Val Value="100"/>
                </Operator>
            </TestValue>
            <Action Copilot="True" Condition="TestValueFalse" SpecialAction="WaitUntilTestValueValidated"/>
        </Test>
        <Test>
            <TestValue>
                <Operator OpType="EQUAL" Tolerance="2">
                    <Val Code="(A:SPOILERS RIGHT POSITION, percent)"/>
                    <Val Value="100"/>
                </Operator>
            </TestValue>
            <Action Copilot="True" Condition="TestValueFalse" SpecialAction="WaitUntilTestValueValidated"/>
        </Test>
        <Action Copilot="True" Condition="TestValueFalse" Once="False" Code="(&gt;B:HANDLING_Spoilers_Deploy)"/>
    </Sequence>
</Checkpoint>
```


### Advanced Checkpoint Example

Here we have a more complex example of two checkpoints that share *variables* (created in the [`<Action />`](../checklist-xml-properties/#action-) element using the **StoreVar** attribute) and these variables are also being used to ensure that only one of two sequences will actually be executed. A more thorough explanation of the example is given at the end:

``` xml
<Checkpoint Id="Magneto_150_RPM_Max_Decrease">
    <CheckpointDesc SubjectTT="@package-name,TT:GAME.CHECKLIST_MAGNETOS" ExpectationTT="@package-name,TT:GAME.CHECKLIST_150RPM_MAX_DECREASE"/>
    <Action Condition="Init" StoreVar="Magneto_RPM_BOTH" Value="0"/>
    <Action Condition="Init" StoreVar="Magneto_RPM_LEFT" Value="0"/>
    <Action Condition="Init" StoreVar="Magneto_RPM_RIGHT" Value="0"/>
    <Sequence SeqType="Ordered">
        <Test>
            <TestValue>
                <Operator OpType="And">
                    <Val SimVarName="RECIP ENG LEFT MAGNETO:1" Units="Boolean"/>
                    <Val SimVarName="RECIP ENG RIGHT MAGNETO:1" Units="Boolean"/>
                </Operator>
            </TestValue>
            <Duration Value="1.0" Cumulative="False"/>
            <Once>True</Once>
            <Instrument id="MAGNETO"/>
            <Action Copilot="True" Condition="TestValueFalse" Once="true" EventID="MAGNETO_BOTH"/>
            <Action Condition="TestValueTrue" Once="false" StoreVar="Magneto_RPM_BOTH">
                <Val SimVarName="GENERAL ENG RPM:1" Units="rpm"/>
            </Action>
        </Test>
      
        <Sequence SeqType="Unordered">
            <Sequence SeqType="Ordered">
                <Once>True</Once>
                <Test>
                    <TestValue>
                        <Operator OpType="OR"> <!-- Skips if Magneto_RPM_RIGHT is already set -->
                            <Val ReadVar="Magneto_RPM_RIGHT"/>
                            <Operator OpType="And">
                                <Val SimVarName="RECIP ENG LEFT MAGNETO:1" Units="Boolean"/>
                                <Operator OpType="Not">
                                    <Val SimVarName="RECIP ENG RIGHT MAGNETO:1" Units="Boolean"/>
                                </Operator>
                            </Operator>
                        </Operator>
                    </TestValue>
                    <Duration Value="1.5" Cumulative="False"/>
                    <Instrument id="MAGNETO"/>
                    <Action Copilot="True" Condition="TestValueFalse" Once="true" EventID="MAGNETO_LEFT"/>
                </Test>
                <Test>
                    <TestValue>
                        <Operator OpType="OR"> <!-- Skips if Magneto_RPM_RIGHT is already set -->
                            <Val ReadVar="Magneto_RPM_RIGHT"/>
                            <Operator OpType="Greater">
                                <Val SimVarName="GENERAL ENG RPM:1" Units="rpm"/>
                                <Operator OpType="Minus">
                                    <Val ReadVar="Magneto_RPM_BOTH"/>
                                    <Val Value="150"/>
                                </Operator>
                            </Operator>
                        </Operator>
                    </TestValue>
                </Test>
                <Test> <!-- Store the current rpm in Magneto_RPM_LEFT, unless Magneto_RPM_RIGHT is already set -->
                    <TestValue>
                        <Operator OpType="OR"> <!-- Verifies if one of the var is set -->
                            <Val ReadVar="Magneto_RPM_LEFT"/>
                            <Val ReadVar="Magneto_RPM_RIGHT"/>
                        </Operator>
                    </TestValue>
                    <Action Condition="TestValueFalse" Once="True" StoreVar="Magneto_RPM_LEFT">
                        <Val SimVarName="GENERAL ENG RPM:1" Units="rpm"/>
                    </Action>
                </Test>
           </Sequence>
 
           <Sequence SeqType="Ordered">
                <Once>True</Once>
                <Test>
                    <TestValue>
                        <Operator OpType="OR"> <!-- Skips if Magneto_RPM_LEFT is already set -->
                            <Val ReadVar="Magneto_RPM_LEFT"/>
                            <Operator OpType="And">
                                <Val SimVarName="RECIP ENG RIGHT MAGNETO:1" Units="Boolean"/>
                                <Operator OpType="Not">
                                    <Val SimVarName="RECIP ENG LEFT MAGNETO:1" Units="Boolean"/>
                                </Operator>
                            </Operator>
                        </Operator>
                    </TestValue>
                    <Duration Value="1.5" Cumulative="False"/>
                    <Instrument id="MAGNETO"/>
                    <Action Copilot="True" Condition="TestValueFalse" Once="true" EventID="MAGNETO_RIGHT"/>
                </Test>
                <Test>
                    <TestValue>
                        <Operator OpType="OR"> <!-- Skips if Magneto_RPM_LEFT is already set -->
                            <Val ReadVar="Magneto_RPM_LEFT"/>
                            <Operator OpType="Greater">
                                <Val SimVarName="GENERAL ENG RPM:1" Units="rpm"/>
                                <Operator OpType="Minus">
                                    <Val ReadVar="Magneto_RPM_BOTH"/>
                                    <Val Value="150"/>
                                </Operator>
                            </Operator>
                        </Operator>
                    </TestValue>
                </Test>
                <Test> <!-- Store the current rpm in Magneto_RPM_RIGHT, unless Magneto_RPM_LEFT is already set -->
                    <TestValue>
                        <Operator OpType="OR"> <!-- Verifies if one of the var is set -->
                            <Val ReadVar="Magneto_RPM_LEFT"/>
                            <Val ReadVar="Magneto_RPM_RIGHT"/>
                        </Operator>
                    </TestValue>
                    <Action Condition="TestValueFalse" Once="True" StoreVar="Magneto_RPM_RIGHT">
                        <Val SimVarName="GENERAL ENG RPM:1" Units="rpm"/>
                    </Action>
                </Test>
            </Sequence>
        </Sequence>
    </Sequence>
</Checkpoint>
      
<Checkpoint Id="Magneto_50_RPM_Difference_Max">
    <CheckpointDesc SubjectTT="@package-name,TT:GAME.CHECKLIST_MAGNETOS" ExpectationTT="@package-name,TT:GAME.CHECKLIST_50RPM_MAX_DIFFERENCE"/>
    <Sequence SeqType="Ordered">
        <Sequence SeqType="Ordered">
            <Once>True</Once>
            <Test>
                <TestValue>
                    <Operator OpType="OR"> <!-- Skips if Magneto_RPM_RIGHT is already set -->
                        <Val ReadVar="Magneto_RPM_RIGHT"/>
                        <Operator OpType="And">
                            <Val SimVarName="RECIP ENG RIGHT MAGNETO:1" Units="Boolean"/>
                            <Operator OpType="Not">
                                <Val SimVarName="RECIP ENG LEFT MAGNETO:1" Units="Boolean"/>
                            </Operator>
                        </Operator>
                    </Operator>
                </TestValue>
                <Duration Value="1.5" Cumulative="False"/>
                <Instrument id="MAGNETO"/>
                <Action Copilot="True" Condition="TestValueFalse" Once="true" EventID="MAGNETO_RIGHT"/>
            </Test>
            <Test>
                <TestValue>
                    <Val ReadVar="Magneto_RPM_RIGHT"/>
                </TestValue>
                <Action Condition="TestValueFalse" Once="True" StoreVar="Magneto_RPM_RIGHT">
                    <Val SimVarName="GENERAL ENG RPM:1" Units="rpm"/>
                </Action>
            </Test>
        </Sequence>
    
        <Sequence SeqType="Ordered">
            <Once>True</Once>
            <Test>
                <TestValue>
                    <Operator OpType="OR"> <!-- Skips if Magneto_RPM_LEFT is already set -->
                        <Val ReadVar="Magneto_RPM_LEFT"/>
                        <Operator OpType="And">
                            <Val SimVarName="RECIP ENG LEFT MAGNETO:1" Units="Boolean"/>
                            <Operator OpType="Not">
                                <Val SimVarName="RECIP ENG RIGHT MAGNETO:1" Units="Boolean"/>
                            </Operator>
                        </Operator>
                    </Operator>
                </TestValue>
                <Duration Value="1.5" Cumulative="False"/>
                <Instrument id="MAGNETO"/>
                <Action Copilot="True" Condition="TestValueFalse" Once="true" EventID="MAGNETO_LEFT"/>
            </Test>
            <Test>
                <TestValue>
                    <Val ReadVar="Magneto_RPM_LEFT"/>
                </TestValue>
                <Action Condition="TestValueFalse" Once="True" StoreVar="Magneto_RPM_LEFT">
                    <Val SimVarName="GENERAL ENG RPM:1" Units="rpm"/>
                </Action>
            </Test>
        </Sequence>
     
        <Test>
            <TestValue>
                <Operator OpType="Equal" Tolerance="50">
                    <Val ReadVar="Magneto_RPM_LEFT"/>
                    <Val ReadVar="Magneto_RPM_RIGHT"/>
                </Operator>
            </TestValue>
        </Test>
    </Sequence>
</Checkpoint>
```

So, how does this last example work? The user is supposed to set the magneto to "Both", then wait some time for the {{< glossterm >}}rpm{{< /glossterm >}} to stabilize, then measure the current RPM. He then does the same for "Left" and "Right", in any order. The RPM for "Left" or "Right" should be no less than 150 RPM below the RPM for "Both". The RPM for "Left" and "Right" should not be further apart than 50 RPM.

Here, the first checkpoint starts by initializing variables to 0, to avoid possible side-effects. Then, the first test measures the RPM for the "Both" setting. The following *un-ordered* sequence is composed of two *ordered* sequences, each set up so that only one actually needs to be properly executed, one for "Left" and the other for "Right". The sequence waits 1.5 seconds in the correct settings, and measures the RPM. The difference of RPM between "Both" and "Left/Right" is computed, and if small enough, the corresponding RPM is stored in the appropriate variable. The other "Right/Left" variable will keep a value of 0.

In the second checkpoint, only one of the first two ordered sub-sequences is actually executed, and the other is skipped, based on which variable among "Left" and "Right" is set, and which still contains 0. The correct sequence will set the corresponding "Left/Right" settings, and measure the RPM. Finally, the last test verifies that the two "Left" and "Right" variables are close enough.


### Modular Aircraft Checklist Examples

This example - based on the XCub aircraft - is an illustration of how checklists can be created to take advantage of the [Modular SimObject](../../../modular-simobjects/) architecture.

The structure of the XCub package is as follows:

-   In the *common* checklist folder there is the library file with all the checkpoints for all the variants, along with a checklist file with pages, blocks, and calls to checkpoints that are common to all variants.

-   In the relevant *attachment* folders you can find a checklist folder that contains pages, blocks, and calls to checkpoints that are specific to each attachment and these files also contain *merging operations*.

-   In each of the *preset* folders, there is a checklist folder with a checklist XML file containing automerge options. If necessary, there could also be calls to checkpoints that are specific to the preset and as well as *merging operations* (but that's not required in this example).


{{< callout context="caution" title="IMPORTANT!" icon="outline/alert-triangle" >}}

All checklist files (in the common, attachments, and presets folders) **must have an identical name to be merged correctly**.

{{< /callout >}}


#### Syntax

Let's look at a single page found in the checklist XML in the *common* folder. This is the page "Empennage" included in the step PREFLIGHT\_GATE:

``` xml
<?xml-model version="1.0" encoding="utf-8"?>
<SimBase.Document Type="Checklist" version="1.0">
    <Checklist.Checklist>
        <Step ChecklistStepId="PREFLIGHT_GATE">
            <Page SubjectTT="@package-name,TT:GAME.CHECKLIST_PREFLIGHT_INSPECTION_EMPENNAGE">
                  <!-- /////////////////EMPENNAGE -->
                  <Checkpoint ReferenceId="XCUB_TAIL_BRACES_WIRES_CHECK_SECURE" LevelOfDetail="PRO"/>
                  <Checkpoint ReferenceId="XCUB_DORSAL_FIN_CHECK_SECURE" LevelOfDetail="PRO"/>
                  <Checkpoint ReferenceId="XCUB_TRIM_JACK_SCREW_CHECK_CONDITION" LevelOfDetail="PRO"/>
                  <Checkpoint ReferenceId="XCUB_HINGES_CHECK" LevelOfDetail="PRO"/>
                  <Checkpoint ReferenceId="XCUB_GAP_SEALS_CHECK" LevelOfDetail="PRO"/>
                  <Checkpoint ReferenceId="XCUB_SURFACES_CHECK" LevelOfDetail="STANDARD"/>
                  <Checkpoint ReferenceId="XCUB_TAILWHEEL_AND_SPRINGS_CHECK_CONDITION" LevelOfDetail="STANDARD"/>
                  <Checkpoint ReferenceId="XCUB_RUDDER_CABLES_CHECK_CONDITION" LevelOfDetail="PRO"/>
                  <Checkpoint ReferenceId="TIE_DOWN_REMOVE" LevelOfDetail="STANDARD"/>
             </Page>
         </Step>
     </Checklist.Checklist>
</SimBase.Document>
```

We need to include a checkpoint related to the **ventral fin** which is only present with the floats attachments. For this we need to add a new checkpoint into the relevant attachment checklist files. In these files we need to create Steps and Pages (and - if relevant - Blocks) with the same `SubjectTT` as shown above so that the new checkpoint will be added into the correct page (and Block) of the final checklist. For example:

``` xml
<?xml-model version="1.0" encoding="utf-8"?>
<SimBase.Document Type="Checklist" version="1,0">
    <Checklist.Checklist>
        <Step ChecklistStepId="PREFLIGHT_GATE">
            <Page SubjectTT="@package-name,TT:GAME.CHECKLIST_PREFLIGHT_INSPECTION_EMPENNAGE">
                <Checkpoint ReferenceId="XCUB_VENTRAL_FIN_CHECK" LevelOfDetail="PRO"/>
            </Page>
        </Step>
    </Checklist.Checklist>
</SimBase.Document>
```

This will add the new checkpoint to the Empennage page, however it will add it to the *bottom* of the page, as the last element. To move it where it should be - in this example it should be before the checkpoint “TIE\_DOWN\_REMOVE” - we use the [`<MoveEntry>`](../../../modular-simobject-xml-properties/#moveentry) element within the page:

``` xml
<MoveEntry Node="Checkpoint" ReferenceId="ReferenceId_of_the_checkpoint_before_which_the_below_checkpoint_will_be_moved">
    <Checkpoint ReferenceId="ReferenceId_of_the_checkpoint_to_be_moved"/>
</MoveEntry>
```

The actual XML will now look something like this:

``` xml
<Page SubjectTT="@package-name,TT:GAME.CHECKLIST_PREFLIGHT_INSPECTION_EMPENNAGE">
    <Checkpoint ReferenceId="XCUB_VENTRAL_FIN_CHECK" LevelOfDetail="PRO"/>
    <MoveEntry Node="Checkpoint" ReferenceId="TIE_DOWN_REMOVE">
        <Checkpoint ReferenceId="XCUB_VENTRAL_FIN_CHECK"/>
    </MoveEntry>
</Page>
```

This same process can be performed for blocks and pages, as illustrated by the following examples:

``` xml
<!-- Add and move a block element -->
<Page SubjectTT="@package-name,TT:GAME.CHECKLIST_MY_PAGE">
    <Block SubjectTT="@package-name,TT:GAME.CHECKLIST_MY_NEW_BLOCK">
        <!-- MY NEW BLOCK CONTENT -->
    </Block>
    <MoveEntry Node="Checkpoint" ReferenceId="ReferenceId_of_the_checkpoint_before_which_the_below_block_will_be_moved">
        <Block SubjectTT="@package-name,TT:GAME.CHECKLIST_MY_NEW_BLOCK"/>
    </MoveEntry>
</Page>
<!-- To add and move a page before another page inside a Step -->
<Step ChecklistStepId="MY_STEP">
    <Page SubjectTT="@package-name,TT:GAME.CHECKLIST_MY_NEW_PAGE">
            <!-- MY NEW PAGE CONTENT-->
    </Page>
    <MoveEntry Node="Page" SubjectTT="SubjectTT_of_the_before_before_which_the_below_page_will_be_moved">
        <Page SubjectTT="@package-name,TT:GAME.CHECKLIST_MY_NEW_PAGE"/>
    </MoveEntry>
</Step>
```

It is possible to add several elements inside a [`<MoveEntry>`](../../../modular-simobject-xml-properties/#moveentry) element, thus moving several elements at once. The elements being moved will maintain the order that they have been defined in within the move element and will all be moved as a stack before the specified target element.

{{< callout context="note" title="NOTE" icon="outline/bulb" >}}

It is possible to move elements **without** adding them if they are available in the common checklist. For example, if the checkpoints are identical between two presets, but their listed **order** is different, you can use [`<MoveEntry>`](../../../modular-simobject-xml-properties/#moveentry) to rearrange the order.

{{< /callout >}}

With the same logic as adding new elements, it is also possible to *remove* elements coming from the *common* checklist which are not relevant for the current *preset*. Let's look again at an example from the XCub, where we want to remove the checkpoint `XCUB_TAILWHEEL_AND_SPRINGS_CHECK_CONDITION`, which is irrelevant for the amphibious version. For this we'll use the [`<RemoveEntry />`](../../../modular-simobject-xml-properties/#removeentry-) element:

``` xml
<Page SubjectTT="@package-name,TT:GAME.CHECKLIST_PREFLIGHT_INSPECTION_EMPENNAGE">
    <RemoveEntry Node="Checkpoint" ReferenceId="XCUB_TAILWHEEL_AND_SPRINGS_CHECK_CONDITION"/>
</Page>
```

You can use both the *move* and *remove* elements together to create dynamic checklists, for example:

``` xml
<Page SubjectTT="@package-name,TT:GAME.CHECKLIST_PREFLIGHT_INSPECTION_EMPENNAGE">
    <Checkpoint ReferenceId="XCUB_VENTRAL_FIN_CHECK" LevelOfDetail="PRO"/>
    <RemoveEntry Node="Checkpoint" ReferenceId="XCUB_TAILWHEEL_AND_SPRINGS_CHECK_CONDITION"/>
    <MoveEntry Node="Checkpoint" ReferenceId="TIE_DOWN_REMOVE">
        <Checkpoint ReferenceId="XCUB_VENTRAL_FIN_CHECK"/>
    </MoveEntry>
</Page>
```

Finally, to ensure that the merging operations are performed as expected, each checklist file used in a preset has to have the [`AutoMerge` (Attribute)](../../../modular-simobject-xml-properties/#automerge-attribute) set to "False" in the `<SimBase.Document>` element, for example:

``` xml
<?xml-model version="1.0" encoding="utf-8"?>
<SimBase.Document Type="Checklist" version="1,0" AutoMerge="false">
</SimBase.Document>
```

If `AutoMerge` is *not* set to "False", any new elements defined in the *attachments* and *preset* checklists will be **added** to the *common* checklist, and the moving / removing operations will not be performed.


#### Using Indices

In some cases, an additional identification parameter for an element you want to move or remove will be required. For example, if one or more elements are located in the same location *and* have the same base identifier (ie: the "ReferenceId" for checkpoints, or "SubjectTT" for blocks and pages), but you want to move or remove only *one* of them, you will need to supply an `Index` value.

In the example below, we add into the same page two new blocks that have the same `SubjectTT`. We then want to move them to their proper respective location. To differentiate between the two blocks, we give them two different `Index` parameters, so we can now use two separate [`<MoveEntry>`](../../../modular-simobject-xml-properties/#moveentry) to relocate them independently (note, in this case we use a simple integer index, but you can also use any string if you prefer):

{{< callout context="note" title="NOTE" icon="outline/bulb" >}}

This also works with [`<RemoveEntry>`](../../../modular-simobject-xml-properties/#removeentry-).

{{< /callout >}}

``` xml
<Page SubjectTT="@package-name,TT:GAME.CHECKLIST_NORMAL_TAKE_OFF">
    <Block SubjectTT="@package-name,TT:GAME.CHECKLIST_FROM_LAND" LinkId="1" index="0">
    <!-- MY NEW BLOCK CONTENT 1 -->
    </Block>
    <Block SubjectTT="@package-name,TT:GAME.CHECKLIST_FROM_LAND" LinkId="1" index="1">
    <!-- MY NEW BLOCK CONTENT 2 -->
    </Block>
    
    <MoveEntry Node="Checkpoint" ReferenceId="XCUB_THROTTLE_FULL_OPEN">
        <Block SubjectTT="@package-name,TT:GAME.CHECKLIST_FROM_LAND" LinkId="1" index="0"/>
    </MoveEntry>
    
    <MoveEntry Node="Checkpoint" ReferenceId="XCUB_FLAPS_RETRACT_SLOWLY_AFTER_POSITIVE_CLIMB_RATE">
        <Block SubjectTT="@package-name,TT:GAME.CHECKLIST_FROM_LAND" LinkId="1" index="1"/>
    </MoveEntry>
</Page>
```
