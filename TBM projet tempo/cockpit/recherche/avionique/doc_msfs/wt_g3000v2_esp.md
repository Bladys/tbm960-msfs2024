# ESP<no value>
<a href="..\..\..\..\..\template-explorer\" class="link_back_header">[Go back to index]</a>
		<h2 id="top">WorkingTitle\GlassCockpit\G3000v2\BehaviorsV1\ESP.xml</h2>
		<div class="collapsible">Source XML</div>
		<div class="xmlSource collapsibleContent">&lt;ModelBehaviors&gt;
	&lt;Include ModelBehaviorFile=&quot;Asobo\Generic.xml&quot;/&gt;
	&lt;Include RelativeFile=&quot;Inputs.xml&quot;/&gt;

	&lt;!--
		Takes an increment to change a control axis in response to a key event and adjusts it for true airspeed.

		Required params:
		* INCR_CODE - RPN to compute the increment (as a position 16k) to change a control axis in response to a key event.

		Optional params:
		* RETURN_PARAM_NAME - The name to assign the parameter returned by this function. Defaults to INCR_CODE_TAS.
		* INCR_RESP_TAS_HALF - The true airspeed, in knots, at which the input increment is reduced to one-half the
													 original amount. A value less than or equal to zero disables all adjustments to the
													 increment based on airspeed. Defaults to 0.
		* INCR_RESP_TAS_EIGHTH - The true airspeed, in knots, at which the input increment is reduced to one-eighth the
														 original amount. Defaults to 0.

		Returns:
		* #RETURN_PARAM_NAME# - RPN to compute the increment (as a position 16k) to change a control axis in response to a
														key event, after being adjusted for true airspeed.
	--&gt;
	&lt;ParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_TAS&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;RETURN_PARAM_NAME&gt;INCR_CODE_TAS&lt;/RETURN_PARAM_NAME&gt;
			&lt;INCR_RESP_HALF_TAS&gt;0&lt;/INCR_RESP_HALF_TAS&gt;
			&lt;INCR_RESP_EIGHTH_TAS&gt;0&lt;/INCR_RESP_EIGHTH_TAS&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;Condition&gt;
				&lt;Test&gt;
					&lt;Greater&gt;
							&lt;Number&gt;#INCR_RESP_HALF_TAS#&lt;/Number&gt;
							&lt;Number&gt;0&lt;/Number&gt;
					&lt;/Greater&gt;
				&lt;/Test&gt;
				&lt;True&gt;
					&lt;INCR_TAS_RESP_CODE&gt;
						(A:AIRSPEED TRUE, knots) s0 #INCR_RESP_HALF_TAS# &amp;lt; if{
							1 0.5 l0 #INCR_RESP_HALF_TAS# / * -
						} els{
							#INCR_RESP_HALF_TAS# #INCR_RESP_EIGHTH_TAS# &amp;lt; l0 #INCR_RESP_EIGHTH_TAS# &amp;lt; and if{
								0.5 0.375 l0 #INCR_RESP_HALF_TAS# - #INCR_RESP_EIGHTH_TAS# #INCR_RESP_HALF_TAS# - / * -
							} els{
								0.125
							}
						}
					&lt;/INCR_TAS_RESP_CODE&gt;
				&lt;/True&gt;
				&lt;False&gt;
					&lt;INCR_TAS_RESP_CODE&gt;1&lt;/INCR_TAS_RESP_CODE&gt;
				&lt;/False&gt;
			&lt;/Condition&gt;
		&lt;/Parameters&gt;

		&lt;ReturnParameters&gt;
			&lt;#RETURN_PARAM_NAME#&gt;
				#INCR_CODE# #INCR_TAS_RESP_CODE# *
			&lt;/#RETURN_PARAM_NAME#&gt;
		&lt;/ReturnParameters&gt;
	&lt;/ParametersFn&gt;

	&lt;!--
		Takes an increment to change a control axis in response to a key event and adjusts it for key press timing.

		Required params:
		* ID - The name to assign to the key. Should be unique for each key whose press/release timing is independently
					 tracked.
		* INCR_CODE - RPN to compute the increment (as a position 16k) to change a control axis in response to a key event.
		* GET_INPUT_CODE - RPN to retrieve the current input value (as a position 16k).

		Optional params:
		* RETURN_PARAM_NAME - The name to assign the parameter returned by this function. Defaults to INCR_CODE_#ID#.
		* INCR_TIMING_RELEASE_THRESHOLD - The maximum amount of time, in seconds, allowed to separate two consecutive key
																			events while the key is still considered held down. Defaults to 0.2.
		* INCR_TIMING_FACTOR_CODE - RPN to compute the scaling factor to apply to the input increment given a duration for
																which the key has been held. The duration for which the key has been held is at the top
																of the stack when the code is executed. Defaults to code that computes a scaling factor
																of 4 when the duration is least 1 second, a factor of 2 when the duration is between
																0.5 and 1 second, and a factor of 1 otherwise.
		* INCR_NEUTRAL_FACTOR - The scaling factor to apply to the input increment when the key is pressed (not held) and
														the current input value is close to the neutral position. Defaults to 4.
		* INCR_NEUTRAL_EPSILON - The tolerance to use (as a position 16k) when determining if the current input value is
														 close to the neutral position. Defaults to 16.

		Returns:
		* #RETURN_PARAM_NAME# - RPN to compute the increment (as a position 16k) to change a control axis in response to a
														key event, after being adjusted for key press timing.
	--&gt;
	&lt;ParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;RETURN_PARAM_NAME&gt;INCR_CODE_#ID#&lt;/RETURN_PARAM_NAME&gt;
			&lt;INCR_TIMING_RELEASE_THRESHOLD&gt;0.2&lt;/INCR_TIMING_RELEASE_THRESHOLD&gt;
			&lt;INCR_TIMING_FACTOR_CODE&gt;
				s0 0.5 &amp;lt; if{ 1 } els{ l0 1 &amp;lt; if{ 2 } els{ 4 } }
			&lt;/INCR_TIMING_FACTOR_CODE&gt;
			&lt;INCR_NEUTRAL_FACTOR&gt;4&lt;/INCR_NEUTRAL_FACTOR&gt;
			&lt;INCR_NEUTRAL_EPSILON&gt;16&lt;/INCR_NEUTRAL_EPSILON&gt;
		&lt;/Parameters&gt;

		&lt;ReturnParameters&gt;
			&lt;#RETURN_PARAM_NAME#&gt;
				#INCR_CODE# sp0

				(E:SIMULATION TIME, second) sp1
				(O:#ID#_Has_Last_Event, bool) sp2
				(O:#ID#_Last_Event_Time, second) sp3

				l2 l1 l3 &amp;lt; and if{
					0 s2 (&amp;gt;O:#ID#_Has_Last_Event, bool)
				}

				l2 l1 l3 - #INCR_TIMING_RELEASE_THRESHOLD# &amp;lt;= and if{
					(O:#ID#_Held_Time, second) l1 l3 - + s4 (&amp;gt;O:#ID#_Held_Time, second)
				} els{
					0 s4 (&amp;gt;O:#ID#_Held_Time, second)
				}

				1 (&amp;gt;O:#ID#_Has_Last_Event, bool)
				l1 (&amp;gt;O:#ID#_Last_Event_Time, second)

				l0 #INCR_NEUTRAL_FACTOR# 1 l4 0 == #GET_INPUT_CODE# abs #INCR_NEUTRAL_EPSILON# &amp;lt; and ? * l4 #INCR_TIMING_FACTOR_CODE# *
			&lt;/#RETURN_PARAM_NAME#&gt;
		&lt;/ReturnParameters&gt;
	&lt;/ParametersFn&gt;

	&lt;!--
		Creates an input event to manage inputs for a control axis in response to ESP forces. The value of the input event
		tracks an input control axis position. The input control axis position is then modulated by an ESP force to
		generate an output control axis position that is used to set a control axis position within the sim.

		Required params:
		* IE_NAME - The name to use for the input event that manages the control axis.
		* FORCE_VAR - The name of the LVAR (without the L:1: prefix) that provides the ESP force applied to the control axis.
									Positive force deflects the control axis in the positive direction.
		* SET_CONTROL_AXIS_CODE - RPN to set the sim&apos;s control axis position. The position to set is at the top of the
															stack when the code is executed.

		Optional params:
		* OUTPUT_CODE - RPN to transform an input control axis position and ESP force to an output control axis position.
										The input position can be retrieved using (O:ESP_#IE_NAME#_Input), and the ESP force can be
										retrieved using (L:1:#FORCE_VAR#).
	--&gt;
	&lt;Template Name=&quot;WT_G3000_ESP_Control_Axis_Template&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;OUTPUT_CODE&gt;
				(L:1:#FORCE_VAR#) 1 min -1 max @16K * sp0
				(O:ESP_#IE_NAME#_Input) s1 sign @16K * sp2
				l2 l0 - l1 l2 / * l0 + near
			&lt;/OUTPUT_CODE&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;PROCESS_OUTPUT_CODE&gt;#OUTPUT_CODE# #SET_CONTROL_AXIS_CODE#&lt;/PROCESS_OUTPUT_CODE&gt;
		&lt;/Parameters&gt;

		&lt;UseInputEvent ID=&quot;G3000_GIE_Base_Ex1&quot;&gt;
			&lt;INPUT_EVENT_ID_SOURCE&gt;ESP&lt;/INPUT_EVENT_ID_SOURCE&gt;

			&lt;VALUE_UNITS&gt;number&lt;/VALUE_UNITS&gt;
			&lt;VALUE_CODE&gt;(O:ESP_#IE_NAME#_Input)&lt;/VALUE_CODE&gt;

			&lt;INIT_CODE&gt;
				#PROCESS_OUTPUT_CODE#
			&lt;/INIT_CODE&gt;

			&lt;SET_ARG_COUNT&gt;1&lt;/SET_ARG_COUNT&gt;
			&lt;SET_CODE&gt;
				p0 @16K min -@16K max (&amp;gt;O:ESP_#IE_NAME#_Input)
				#PROCESS_OUTPUT_CODE#
			&lt;/SET_CODE&gt;

			&lt;INC_ARG_COUNT&gt;1&lt;/INC_ARG_COUNT&gt;
			&lt;INC_CODE&gt;
				(O:ESP_#IE_NAME#_Input) p0 + (&amp;gt;B:ESP_#IE_NAME#_Set)
			&lt;/INC_CODE&gt;

			&lt;DEC_ARG_COUNT&gt;1&lt;/DEC_ARG_COUNT&gt;
			&lt;DEC_CODE&gt;
				(O:ESP_#IE_NAME#_Input) p0 - (&amp;gt;B:ESP_#IE_NAME#_Set)
			&lt;/DEC_CODE&gt;

			&lt;SCOPED_VAR_TO_WATCH_0&gt;#FORCE_VAR#&lt;/SCOPED_VAR_TO_WATCH_0&gt;
			&lt;SCOPED_VAR_TO_WATCH_0_SCOPE&gt;L&lt;/SCOPED_VAR_TO_WATCH_0_SCOPE&gt;

			&lt;!--
				Even though we don&apos;t use these params, they still need to be declared because G3000_GIE_Base_Ex1 expects them.
				Otherwise we will get warnings.
			--&gt;
			&lt;TT_ICON /&gt;
			&lt;TT_INTERACTION /&gt;
			&lt;TT_INTERACTION_LOCKABLE /&gt;
			&lt;TT_DESCRIPTION /&gt;
			&lt;TT_DESCRIPTION_IS_DYNAMIC /&gt;
			&lt;TT_VALUE /&gt;
			&lt;TT_VALUE_IS_DYNAMIC /&gt;
		&lt;/UseInputEvent&gt;
	&lt;/Template&gt;

	&lt;!--
		Creates an input event to manage inputs for the pitch control axis in response to ESP forces. The input event
		intercepts and uses the ELEVATOR_SET, AXIS_ELEVATOR_SET, ELEVATOR_DOWN, ELEV_DOWN, ELEVATOR_UP, and ELEV_UP key
		events to track an input control axis position as the input event&apos;s value. The input control axis position is then
		modulated by an ESP force to generate an output control axis position that is used to set the sim&apos;s elevator
		position.

		Optional params:
		* IE_NAME - The name to use for the input event that manages the control axis. Defaults to Pitch_Control_Axis.
		* FORCE_VAR - The name of the LVAR (without the L:1: prefix) that provides the ESP force applied to the control axis.
									Positive force deflects the control axis in the positive direction. Defaults to
									Esp_Pitch_Control_Axis_Force.
		* INCR_CODE - RPN to compute the base amount to change the input control axis position (as a position 16k) in
									response to incrementing and decrementing key events. Defaults to 514.
		* INCR_RESP_TAS_HALF - The true airspeed, in knots, at which the input increment is reduced to one-half the base
													 amount. A value less than or equal to zero disables all adjustments to the increment based
													 on airspeed. Defaults to 0.
		* INCR_RESP_TAS_EIGHTH - The true airspeed, in knots, at which the input increment is reduced to one-eighth the
														 base amount. Defaults to 0.
		* INCR_TIMING_RELEASE_THRESHOLD - The maximum amount of time, in seconds, allowed to separate two consecutive
																			input-incrementing or -decrementing key events while the key is still considered
																			held down. Defaults to 0.2.
		* INCR_TIMING_FACTOR_CODE - RPN to compute the scaling factor to apply to the input increment given a duration for
																which the associated key has been held. The duration for which the key has been held is
																at the top of the stack when the code is executed. Defaults to code that computes a
																scaling factor of 4 when the duration is least 1 second, a factor of 2 when the
																duration is between 0.5 and 1 second, and a factor of 1 otherwise.
		* INCR_NEUTRAL_FACTOR - The scaling factor to apply to the input increment when the associated key is pressed (not
														held) and the current input value is close to the neutral position. Defaults to 4.
		* INCR_NEUTRAL_EPSILON - The tolerance to use (as a position 16k) when determining if the current input value is
														 close to the neutral position. Defaults to 16.
		* OUTPUT_CODE - RPN to transform an input control axis position and ESP force to an output control axis position.
										The input position can be retrieved using (O:ESP_#IE_NAME#_Input), and the ESP force can be
										retrieved using (L:1:#FORCE_VAR#).
	--&gt;
	&lt;Template Name=&quot;WT_G3000_ESP_Pitch_Control_Axis_Template&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;IE_NAME&gt;Pitch_Control_Axis&lt;/IE_NAME&gt;
			&lt;FORCE_VAR&gt;Esp_Pitch_Control_Axis_Force&lt;/FORCE_VAR&gt;
			&lt;INCR_CODE&gt;514&lt;/INCR_CODE&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;GET_INPUT_CODE&gt;(O:ESP_#IE_NAME#_Input)&lt;/GET_INPUT_CODE&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_TAS&quot;&gt;
			&lt;/UseParametersFn&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
				&lt;ID&gt;ELEVATOR_DOWN&lt;/ID&gt;
				&lt;INCR_CODE&gt;#INCR_CODE_TAS#&lt;/INCR_CODE&gt;
			&lt;/UseParametersFn&gt;
			&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
				&lt;ID&gt;ELEV_DOWN&lt;/ID&gt;
				&lt;INCR_CODE&gt;#INCR_CODE_TAS#&lt;/INCR_CODE&gt;
			&lt;/UseParametersFn&gt;
			&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
				&lt;ID&gt;ELEVATOR_UP&lt;/ID&gt;
				&lt;INCR_CODE&gt;#INCR_CODE_TAS#&lt;/INCR_CODE&gt;
			&lt;/UseParametersFn&gt;
			&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
				&lt;ID&gt;ELEV_UP&lt;/ID&gt;
				&lt;INCR_CODE&gt;#INCR_CODE_TAS#&lt;/INCR_CODE&gt;
			&lt;/UseParametersFn&gt;
		&lt;/Parameters&gt;

		&lt;UseTemplate Name=&quot;WT_G3000_ESP_Control_Axis_Template&quot;&gt;
			&lt;SET_CONTROL_AXIS_CODE&gt;neg (&amp;gt;K:ELEVATOR_SET)&lt;/SET_CONTROL_AXIS_CODE&gt;

			&lt;BINDING_SET_0&gt;ELEVATOR_SET&lt;/BINDING_SET_0&gt;
			&lt;BINDING_SET_0_EVENT_ID&gt;ELEVATOR_SET&lt;/BINDING_SET_0_EVENT_ID&gt;
			&lt;BINDING_SET_0_EVENT_ID_ONLY&gt;True&lt;/BINDING_SET_0_EVENT_ID_ONLY&gt;
			&lt;BINDING_SET_0_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_SET_0_PARAM_0_IS_DYNAMIC&gt;
			&lt;BINDING_SET_0_PARAM_0&gt;p1 neg&lt;/BINDING_SET_0_PARAM_0&gt;

			&lt;BINDING_SET_1&gt;AXIS_ELEVATOR_SET&lt;/BINDING_SET_1&gt;
			&lt;BINDING_SET_1_EVENT_ID&gt;AXIS_ELEVATOR_SET&lt;/BINDING_SET_1_EVENT_ID&gt;
			&lt;BINDING_SET_1_EVENT_ID_ONLY&gt;True&lt;/BINDING_SET_1_EVENT_ID_ONLY&gt;
			&lt;BINDING_SET_1_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_SET_1_PARAM_0_IS_DYNAMIC&gt;
			&lt;BINDING_SET_1_PARAM_0&gt;p1 neg&lt;/BINDING_SET_1_PARAM_0&gt;

			&lt;BINDING_DEC_0&gt;ELEVATOR_DOWN&lt;/BINDING_DEC_0&gt;
			&lt;BINDING_DEC_0_EVENT_ID&gt;ELEVATOR_DOWN&lt;/BINDING_DEC_0_EVENT_ID&gt;
			&lt;BINDING_DEC_0_EVENT_ID_ONLY&gt;True&lt;/BINDING_DEC_0_EVENT_ID_ONLY&gt;
			&lt;BINDING_DEC_0_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_DEC_0_PARAM_0_IS_DYNAMIC&gt;
			&lt;BINDING_DEC_0_PARAM_0&gt;#INCR_CODE_ELEVATOR_DOWN#&lt;/BINDING_DEC_0_PARAM_0&gt;

			&lt;BINDING_DEC_1&gt;ELEV_DOWN&lt;/BINDING_DEC_1&gt;
			&lt;BINDING_DEC_1_EVENT_ID&gt;ELEV_DOWN&lt;/BINDING_DEC_1_EVENT_ID&gt;
			&lt;BINDING_DEC_1_EVENT_ID_ONLY&gt;True&lt;/BINDING_DEC_1_EVENT_ID_ONLY&gt;
			&lt;BINDING_DEC_1_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_DEC_1_PARAM_0_IS_DYNAMIC&gt;
			&lt;BINDING_DEC_1_PARAM_0&gt;#INCR_CODE_ELEV_DOWN#&lt;/BINDING_DEC_1_PARAM_0&gt;

			&lt;BINDING_INC_0&gt;ELEVATOR_UP&lt;/BINDING_INC_0&gt;
			&lt;BINDING_INC_0_EVENT_ID&gt;ELEVATOR_DOWN&lt;/BINDING_INC_0_EVENT_ID&gt;
			&lt;BINDING_INC_0_EVENT_ID_ONLY&gt;True&lt;/BINDING_INC_0_EVENT_ID_ONLY&gt;
			&lt;BINDING_INC_0_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_INC_0_PARAM_0_IS_DYNAMIC&gt;
			&lt;BINDING_INC_0_PARAM_0&gt;#INCR_CODE_ELEVATOR_UP#&lt;/BINDING_INC_0_PARAM_0&gt;

			&lt;BINDING_INC_1&gt;ELEV_UP&lt;/BINDING_INC_1&gt;
			&lt;BINDING_INC_1_EVENT_ID&gt;ELEV_UP&lt;/BINDING_INC_1_EVENT_ID&gt;
			&lt;BINDING_INC_1_EVENT_ID_ONLY&gt;True&lt;/BINDING_INC_1_EVENT_ID_ONLY&gt;
			&lt;BINDING_INC_1_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_INC_1_PARAM_0_IS_DYNAMIC&gt;
			&lt;BINDING_INC_1_PARAM_0&gt;#INCR_CODE_ELEV_UP#&lt;/BINDING_INC_1_PARAM_0&gt;
		&lt;/UseTemplate&gt;
	&lt;/Template&gt;

	&lt;!--
		Creates an input event to manage inputs for the roll control axis in response to ESP forces. The input event
		intercepts and uses the AILERON_SET, AXIS_AILERONS_SET, CENTER_AILER_RUDDER, AILERONS_LEFT, AILERON_LEFT,
		AILERONS_RIGHT, and AILERON_RIGHT key events to track an input control axis position as the input event&apos;s value.
		The input control axis position is then modulated by an ESP force to generate an output control axis position that
		is used to set the sim&apos;s aileron position.

		Optional params:
		* IE_NAME - The name to use for the input event that manages the control axis. Defaults to Roll_Control_Axis.
		* FORCE_VAR - The name of the LVAR (without the L:1: prefix) that provides the ESP force applied to the control axis.
									Positive force deflects the control axis in the positive direction. Defaults to
									Esp_Roll_Control_Axis_Force.
		* INCR_CODE - RPN to compute the base amount to change the input control axis position (as a position 16k) in
									response to incrementing and decrementing key events. Defaults to 514.
		* INCR_RESP_TAS_HALF - The true airspeed, in knots, at which the input increment is reduced to one-half the base
													 amount. A value less than or equal to zero disables all adjustments to the increment based
													 on airspeed. Defaults to 0.
		* INCR_RESP_TAS_EIGHTH - The true airspeed, in knots, at which the input increment is reduced to one-eighth the
														 base amount. Defaults to 0.
		* INCR_TIMING_RELEASE_THRESHOLD - The maximum amount of time, in seconds, allowed to separate two consecutive
																			input-incrementing or -decrementing key events while the key is still considered
																			held down. Defaults to 0.2.
		* INCR_TIMING_FACTOR_CODE - RPN to compute the scaling factor to apply to the input increment given a duration for
																which the associated key has been held. The duration for which the key has been held is
																at the top of the stack when the code is executed. Defaults to code that computes a
																scaling factor of 4 when the duration is least 1 second, a factor of 2 when the
																duration is between 0.5 and 1 second, and a factor of 1 otherwise.
		* INCR_NEUTRAL_FACTOR - The scaling factor to apply to the input increment when the associated key is pressed (not
														held) and the current input value is close to the neutral position. Defaults to 4.
		* INCR_NEUTRAL_EPSILON - The tolerance to use (as a position 16k) when determining if the current input value is
														 close to the neutral position. Defaults to 16.
		* OUTPUT_CODE - RPN to transform an input control axis position and ESP force to an output control axis position.
										The input position can be retrieved using (O:ESP_#IE_NAME#_Input), and the ESP force can be
										retrieved using (L:1:#FORCE_VAR#).
	--&gt;
	&lt;Template Name=&quot;WT_G3000_ESP_Roll_Control_Axis_Template&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;IE_NAME&gt;Roll_Control_Axis&lt;/IE_NAME&gt;
			&lt;FORCE_VAR&gt;Esp_Roll_Control_Axis_Force&lt;/FORCE_VAR&gt;
			&lt;INCR_CODE&gt;1028&lt;/INCR_CODE&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;GET_INPUT_CODE&gt;(O:ESP_#IE_NAME#_Input)&lt;/GET_INPUT_CODE&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_TAS&quot;&gt;
			&lt;/UseParametersFn&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
				&lt;ID&gt;AILERONS_LEFT&lt;/ID&gt;
				&lt;INCR_CODE&gt;#INCR_CODE_TAS#&lt;/INCR_CODE&gt;
			&lt;/UseParametersFn&gt;
			&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
				&lt;ID&gt;AILERON_LEFT&lt;/ID&gt;
				&lt;INCR_CODE&gt;#INCR_CODE_TAS#&lt;/INCR_CODE&gt;
			&lt;/UseParametersFn&gt;
			&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
				&lt;ID&gt;AILERONS_RIGHT&lt;/ID&gt;
				&lt;INCR_CODE&gt;#INCR_CODE_TAS#&lt;/INCR_CODE&gt;
			&lt;/UseParametersFn&gt;
			&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
				&lt;ID&gt;AILERON_RIGHT&lt;/ID&gt;
				&lt;INCR_CODE&gt;#INCR_CODE_TAS#&lt;/INCR_CODE&gt;
			&lt;/UseParametersFn&gt;
		&lt;/Parameters&gt;

		&lt;UseTemplate Name=&quot;WT_G3000_ESP_Control_Axis_Template&quot;&gt;
			&lt;SET_CONTROL_AXIS_CODE&gt;neg (&amp;gt;K:AILERON_SET)&lt;/SET_CONTROL_AXIS_CODE&gt;

			&lt;BINDING_SET_0&gt;AILERON_SET&lt;/BINDING_SET_0&gt;
			&lt;BINDING_SET_0_EVENT_ID&gt;AILERON_SET&lt;/BINDING_SET_0_EVENT_ID&gt;
			&lt;BINDING_SET_0_EVENT_ID_ONLY&gt;True&lt;/BINDING_SET_0_EVENT_ID_ONLY&gt;
			&lt;BINDING_SET_0_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_SET_0_PARAM_0_IS_DYNAMIC&gt;
			&lt;BINDING_SET_0_PARAM_0&gt;p1 neg&lt;/BINDING_SET_0_PARAM_0&gt;

			&lt;BINDING_SET_1&gt;AXIS_AILERONS_SET&lt;/BINDING_SET_1&gt;
			&lt;BINDING_SET_1_EVENT_ID&gt;AXIS_AILERONS_SET&lt;/BINDING_SET_1_EVENT_ID&gt;
			&lt;BINDING_SET_1_EVENT_ID_ONLY&gt;True&lt;/BINDING_SET_1_EVENT_ID_ONLY&gt;
			&lt;BINDING_SET_1_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_SET_1_PARAM_0_IS_DYNAMIC&gt;
			&lt;BINDING_SET_1_PARAM_0&gt;p1 neg&lt;/BINDING_SET_1_PARAM_0&gt;

			&lt;BINDING_SET_2&gt;CENTER_AILER_RUDDER&lt;/BINDING_SET_2&gt;
			&lt;BINDING_SET_2_EVENT_ID&gt;CENTER_AILER_RUDDER&lt;/BINDING_SET_2_EVENT_ID&gt;
			&lt;BINDING_SET_2_EVENT_ID_ONLY&gt;True&lt;/BINDING_SET_2_EVENT_ID_ONLY&gt;
			&lt;BINDING_SET_2_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_SET_2_PARAM_0_IS_DYNAMIC&gt;
			&lt;BINDING_SET_2_PARAM_0&gt;0 (&amp;gt;K:RUDDER_SET) p1 neg&lt;/BINDING_SET_2_PARAM_0&gt;

			&lt;BINDING_DEC_0&gt;AILERONS_LEFT&lt;/BINDING_DEC_0&gt;
			&lt;BINDING_DEC_0_EVENT_ID&gt;AILERONS_LEFT&lt;/BINDING_DEC_0_EVENT_ID&gt;
			&lt;BINDING_DEC_0_EVENT_ID_ONLY&gt;True&lt;/BINDING_DEC_0_EVENT_ID_ONLY&gt;
			&lt;BINDING_DEC_0_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_DEC_0_PARAM_0_IS_DYNAMIC&gt;
			&lt;BINDING_DEC_0_PARAM_0&gt;#INCR_CODE_AILERONS_LEFT#&lt;/BINDING_DEC_0_PARAM_0&gt;

			&lt;BINDING_DEC_1&gt;AILERON_LEFT&lt;/BINDING_DEC_1&gt;
			&lt;BINDING_DEC_1_EVENT_ID&gt;AILERON_LEFT&lt;/BINDING_DEC_1_EVENT_ID&gt;
			&lt;BINDING_DEC_1_EVENT_ID_ONLY&gt;True&lt;/BINDING_DEC_1_EVENT_ID_ONLY&gt;
			&lt;BINDING_DEC_1_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_DEC_1_PARAM_0_IS_DYNAMIC&gt;
			&lt;BINDING_DEC_1_PARAM_0&gt;#INCR_CODE_AILERON_LEFT#&lt;/BINDING_DEC_1_PARAM_0&gt;

			&lt;BINDING_INC_0&gt;AILERONS_RIGHT&lt;/BINDING_INC_0&gt;
			&lt;BINDING_INC_0_EVENT_ID&gt;AILERONS_RIGHT&lt;/BINDING_INC_0_EVENT_ID&gt;
			&lt;BINDING_INC_0_EVENT_ID_ONLY&gt;True&lt;/BINDING_INC_0_EVENT_ID_ONLY&gt;
			&lt;BINDING_INC_0_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_INC_0_PARAM_0_IS_DYNAMIC&gt;
			&lt;BINDING_INC_0_PARAM_0&gt;#INCR_CODE_AILERONS_RIGHT#&lt;/BINDING_INC_0_PARAM_0&gt;

			&lt;BINDING_INC_1&gt;AILERON_RIGHT&lt;/BINDING_INC_1&gt;
			&lt;BINDING_INC_1_EVENT_ID&gt;AILERON_RIGHT&lt;/BINDING_INC_1_EVENT_ID&gt;
			&lt;BINDING_INC_1_EVENT_ID_ONLY&gt;True&lt;/BINDING_INC_1_EVENT_ID_ONLY&gt;
			&lt;BINDING_INC_1_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_INC_1_PARAM_0_IS_DYNAMIC&gt;
			&lt;BINDING_INC_1_PARAM_0&gt;#INCR_CODE_AILERON_RIGHT#&lt;/BINDING_INC_1_PARAM_0&gt;
		&lt;/UseTemplate&gt;
	&lt;/Template&gt;

&lt;/ModelBehaviors&gt;
</div>
  <p> </p>

  <p> </p>

		<h3>Includes</h3>
		<ul>
			<li>
				ModelBehaviorFile: 
				<a href="../../../../../asobo/generic/">Asobo\Generic.xml</a>
			</li>
			<li>
				RelativeFile: 
				<a href="../inputs/">Inputs.xml</a>
			</li>
		</ul>
		<h3>Templates</h3>
		<div class="collapsible">Template list</div>
		<div class="collapsibleContent">
			<ol class="minitoc-list">
				<li>
					<a href="#wt_g3000_esp_control_axis_template">WT_G3000_ESP_Control_Axis_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_esp_pitch_control_axis_template">WT_G3000_ESP_Pitch_Control_Axis_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_esp_roll_control_axis_template">WT_G3000_ESP_Roll_Control_Axis_Template </a>
				</li>
			</ol>
		</div>
		<ul>
			<li>
				<h4 id="wt_g3000_esp_control_axis_template">WT_G3000_ESP_Control_Axis_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_ESP_Control_Axis_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;OUTPUT_CODE&gt;
				(L:1:#FORCE_VAR#) 1 min -1 max @16K * sp0
				(O:ESP_#IE_NAME#_Input) s1 sign @16K * sp2
				l2 l0 - l1 l2 / * l0 + near
			&lt;/OUTPUT_CODE&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Override&quot;&gt;
		&lt;PROCESS_OUTPUT_CODE&gt;#OUTPUT_CODE# #SET_CONTROL_AXIS_CODE#&lt;/PROCESS_OUTPUT_CODE&gt;
	&lt;/Parameters&gt;
	&lt;UseInputEvent ID=&quot;G3000_GIE_Base_Ex1&quot;&gt;
		&lt;INPUT_EVENT_ID_SOURCE&gt;ESP&lt;/INPUT_EVENT_ID_SOURCE&gt;
		&lt;VALUE_UNITS&gt;number&lt;/VALUE_UNITS&gt;
		&lt;VALUE_CODE&gt;(O:ESP_#IE_NAME#_Input)&lt;/VALUE_CODE&gt;
		&lt;INIT_CODE&gt;
				#PROCESS_OUTPUT_CODE#
			&lt;/INIT_CODE&gt;
		&lt;SET_ARG_COUNT&gt;1&lt;/SET_ARG_COUNT&gt;
		&lt;SET_CODE&gt;
				p0 @16K min -@16K max (&amp;gt;O:ESP_#IE_NAME#_Input)
				#PROCESS_OUTPUT_CODE#
			&lt;/SET_CODE&gt;
		&lt;INC_ARG_COUNT&gt;1&lt;/INC_ARG_COUNT&gt;
		&lt;INC_CODE&gt;
				(O:ESP_#IE_NAME#_Input) p0 + (&amp;gt;B:ESP_#IE_NAME#_Set)
			&lt;/INC_CODE&gt;
		&lt;DEC_ARG_COUNT&gt;1&lt;/DEC_ARG_COUNT&gt;
		&lt;DEC_CODE&gt;
				(O:ESP_#IE_NAME#_Input) p0 - (&amp;gt;B:ESP_#IE_NAME#_Set)
			&lt;/DEC_CODE&gt;
		&lt;SCOPED_VAR_TO_WATCH_0&gt;#FORCE_VAR#&lt;/SCOPED_VAR_TO_WATCH_0&gt;
		&lt;SCOPED_VAR_TO_WATCH_0_SCOPE&gt;L&lt;/SCOPED_VAR_TO_WATCH_0_SCOPE&gt;
		&lt;TT_ICON/&gt;
		&lt;TT_INTERACTION/&gt;
		&lt;TT_INTERACTION_LOCKABLE/&gt;
		&lt;TT_DESCRIPTION/&gt;
		&lt;TT_DESCRIPTION_IS_DYNAMIC/&gt;
		&lt;TT_VALUE/&gt;
		&lt;TT_VALUE_IS_DYNAMIC/&gt;
	&lt;/UseInputEvent&gt;
&lt;/Template&gt;
</div>
				<p class="mb_params">Parameters initialization:</p>
				<ul>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>OUTPUT_CODE (using FORCE_VAR, IE_NAME)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersOverride">Override</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>PROCESS_OUTPUT_CODE (using OUTPUT_CODE, SET_CONTROL_AXIS_CODE)</li>
							</ul>
						</div>
					</li>
				</ul>
				<div>
					<p class="mb_params">Parameters set:</p>
					<ul>
						<li>INPUT_EVENT_ID_SOURCE</li>
						<li>VALUE_UNITS</li>
						<li>VALUE_CODE (using IE_NAME)</li>
						<li>INIT_CODE (using PROCESS_OUTPUT_CODE)</li>
						<li>SET_ARG_COUNT</li>
						<li>SET_CODE (using IE_NAME, PROCESS_OUTPUT_CODE)</li>
						<li>INC_ARG_COUNT</li>
						<li>INC_CODE (using IE_NAME)</li>
						<li>DEC_ARG_COUNT</li>
						<li>DEC_CODE (using IE_NAME)</li>
						<li>SCOPED_VAR_TO_WATCH_0 (using FORCE_VAR)</li>
						<li>SCOPED_VAR_TO_WATCH_0_SCOPE</li>
						<li>TT_ICON</li>
						<li>TT_INTERACTION</li>
						<li>TT_INTERACTION_LOCKABLE</li>
						<li>TT_DESCRIPTION</li>
						<li>TT_DESCRIPTION_IS_DYNAMIC</li>
						<li>TT_VALUE</li>
						<li>TT_VALUE_IS_DYNAMIC</li>
					</ul>
				</div>
				<div class="link_back_container">
					<a href="#top" class="link_back">[Go back to top]</a>
					<a href="..\..\..\..\..\template-explorer\" class="link_back">[Go back to index]</a>
				</div>
			</li>
			<li>
				<h4 id="wt_g3000_esp_pitch_control_axis_template">WT_G3000_ESP_Pitch_Control_Axis_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_ESP_Pitch_Control_Axis_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;IE_NAME&gt;Pitch_Control_Axis&lt;/IE_NAME&gt;
		&lt;FORCE_VAR&gt;Esp_Pitch_Control_Axis_Force&lt;/FORCE_VAR&gt;
		&lt;INCR_CODE&gt;514&lt;/INCR_CODE&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Override&quot;&gt;
		&lt;GET_INPUT_CODE&gt;(O:ESP_#IE_NAME#_Input)&lt;/GET_INPUT_CODE&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_TAS&quot;/&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
			&lt;ID&gt;ELEVATOR_DOWN&lt;/ID&gt;
			&lt;INCR_CODE&gt;#INCR_CODE_TAS#&lt;/INCR_CODE&gt;
		&lt;/UseParametersFn&gt;
		&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
			&lt;ID&gt;ELEV_DOWN&lt;/ID&gt;
			&lt;INCR_CODE&gt;#INCR_CODE_TAS#&lt;/INCR_CODE&gt;
		&lt;/UseParametersFn&gt;
		&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
			&lt;ID&gt;ELEVATOR_UP&lt;/ID&gt;
			&lt;INCR_CODE&gt;#INCR_CODE_TAS#&lt;/INCR_CODE&gt;
		&lt;/UseParametersFn&gt;
		&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
			&lt;ID&gt;ELEV_UP&lt;/ID&gt;
			&lt;INCR_CODE&gt;#INCR_CODE_TAS#&lt;/INCR_CODE&gt;
		&lt;/UseParametersFn&gt;
	&lt;/Parameters&gt;
	&lt;UseTemplate Name=&quot;WT_G3000_ESP_Control_Axis_Template&quot;&gt;
		&lt;SET_CONTROL_AXIS_CODE&gt;neg (&amp;gt;K:ELEVATOR_SET)&lt;/SET_CONTROL_AXIS_CODE&gt;
		&lt;BINDING_SET_0&gt;ELEVATOR_SET&lt;/BINDING_SET_0&gt;
		&lt;BINDING_SET_0_EVENT_ID&gt;ELEVATOR_SET&lt;/BINDING_SET_0_EVENT_ID&gt;
		&lt;BINDING_SET_0_EVENT_ID_ONLY&gt;True&lt;/BINDING_SET_0_EVENT_ID_ONLY&gt;
		&lt;BINDING_SET_0_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_SET_0_PARAM_0_IS_DYNAMIC&gt;
		&lt;BINDING_SET_0_PARAM_0&gt;p1 neg&lt;/BINDING_SET_0_PARAM_0&gt;
		&lt;BINDING_SET_1&gt;AXIS_ELEVATOR_SET&lt;/BINDING_SET_1&gt;
		&lt;BINDING_SET_1_EVENT_ID&gt;AXIS_ELEVATOR_SET&lt;/BINDING_SET_1_EVENT_ID&gt;
		&lt;BINDING_SET_1_EVENT_ID_ONLY&gt;True&lt;/BINDING_SET_1_EVENT_ID_ONLY&gt;
		&lt;BINDING_SET_1_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_SET_1_PARAM_0_IS_DYNAMIC&gt;
		&lt;BINDING_SET_1_PARAM_0&gt;p1 neg&lt;/BINDING_SET_1_PARAM_0&gt;
		&lt;BINDING_DEC_0&gt;ELEVATOR_DOWN&lt;/BINDING_DEC_0&gt;
		&lt;BINDING_DEC_0_EVENT_ID&gt;ELEVATOR_DOWN&lt;/BINDING_DEC_0_EVENT_ID&gt;
		&lt;BINDING_DEC_0_EVENT_ID_ONLY&gt;True&lt;/BINDING_DEC_0_EVENT_ID_ONLY&gt;
		&lt;BINDING_DEC_0_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_DEC_0_PARAM_0_IS_DYNAMIC&gt;
		&lt;BINDING_DEC_0_PARAM_0&gt;#INCR_CODE_ELEVATOR_DOWN#&lt;/BINDING_DEC_0_PARAM_0&gt;
		&lt;BINDING_DEC_1&gt;ELEV_DOWN&lt;/BINDING_DEC_1&gt;
		&lt;BINDING_DEC_1_EVENT_ID&gt;ELEV_DOWN&lt;/BINDING_DEC_1_EVENT_ID&gt;
		&lt;BINDING_DEC_1_EVENT_ID_ONLY&gt;True&lt;/BINDING_DEC_1_EVENT_ID_ONLY&gt;
		&lt;BINDING_DEC_1_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_DEC_1_PARAM_0_IS_DYNAMIC&gt;
		&lt;BINDING_DEC_1_PARAM_0&gt;#INCR_CODE_ELEV_DOWN#&lt;/BINDING_DEC_1_PARAM_0&gt;
		&lt;BINDING_INC_0&gt;ELEVATOR_UP&lt;/BINDING_INC_0&gt;
		&lt;BINDING_INC_0_EVENT_ID&gt;ELEVATOR_DOWN&lt;/BINDING_INC_0_EVENT_ID&gt;
		&lt;BINDING_INC_0_EVENT_ID_ONLY&gt;True&lt;/BINDING_INC_0_EVENT_ID_ONLY&gt;
		&lt;BINDING_INC_0_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_INC_0_PARAM_0_IS_DYNAMIC&gt;
		&lt;BINDING_INC_0_PARAM_0&gt;#INCR_CODE_ELEVATOR_UP#&lt;/BINDING_INC_0_PARAM_0&gt;
		&lt;BINDING_INC_1&gt;ELEV_UP&lt;/BINDING_INC_1&gt;
		&lt;BINDING_INC_1_EVENT_ID&gt;ELEV_UP&lt;/BINDING_INC_1_EVENT_ID&gt;
		&lt;BINDING_INC_1_EVENT_ID_ONLY&gt;True&lt;/BINDING_INC_1_EVENT_ID_ONLY&gt;
		&lt;BINDING_INC_1_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_INC_1_PARAM_0_IS_DYNAMIC&gt;
		&lt;BINDING_INC_1_PARAM_0&gt;#INCR_CODE_ELEV_UP#&lt;/BINDING_INC_1_PARAM_0&gt;
	&lt;/UseTemplate&gt;
&lt;/Template&gt;
</div>
				<p class="mb_params">Parameters initialization:</p>
				<ul>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>IE_NAME</li>
								<li>FORCE_VAR</li>
								<li>INCR_CODE</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersOverride">Override</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>GET_INPUT_CODE (using IE_NAME)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">ParametersFn used:</p>
							<ul>
								<li>
									<a href="#wt_g3000_esp_adjust_input_incr_param_from_tas">WT_G3000_ESP_Adjust_Input_Incr_Param_From_TAS</a>
								</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">ParametersFn used:</p>
							<ul>
								<li>
									<a href="#wt_g3000_esp_adjust_input_incr_param_from_timing">WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing</a>
									<div>
										<p class="mb_params">Parameters set:</p>
										<ul>
											<li>ID</li>
											<li>INCR_CODE (using INCR_CODE_TAS)</li>
										</ul>
									</div>
								</li>
								<li>
									<a href="#wt_g3000_esp_adjust_input_incr_param_from_timing">WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing</a>
									<div>
										<p class="mb_params">Parameters set:</p>
										<ul>
											<li>ID</li>
											<li>INCR_CODE (using INCR_CODE_TAS)</li>
										</ul>
									</div>
								</li>
								<li>
									<a href="#wt_g3000_esp_adjust_input_incr_param_from_timing">WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing</a>
									<div>
										<p class="mb_params">Parameters set:</p>
										<ul>
											<li>ID</li>
											<li>INCR_CODE (using INCR_CODE_TAS)</li>
										</ul>
									</div>
								</li>
								<li>
									<a href="#wt_g3000_esp_adjust_input_incr_param_from_timing">WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing</a>
									<div>
										<p class="mb_params">Parameters set:</p>
										<ul>
											<li>ID</li>
											<li>INCR_CODE (using INCR_CODE_TAS)</li>
										</ul>
									</div>
								</li>
							</ul>
						</div>
					</li>
				</ul>
				<div>
					<p> </p>
<p class="mb_params">Templates used:</p>
					<ul>
						<li>
							<a href="#wt_g3000_esp_control_axis_template">WT_G3000_ESP_Control_Axis_Template</a>
							<div>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>SET_CONTROL_AXIS_CODE</li>
									<li>BINDING_SET_0</li>
									<li>BINDING_SET_0_EVENT_ID</li>
									<li>BINDING_SET_0_EVENT_ID_ONLY</li>
									<li>BINDING_SET_0_PARAM_0_IS_DYNAMIC</li>
									<li>BINDING_SET_0_PARAM_0</li>
									<li>BINDING_SET_1</li>
									<li>BINDING_SET_1_EVENT_ID</li>
									<li>BINDING_SET_1_EVENT_ID_ONLY</li>
									<li>BINDING_SET_1_PARAM_0_IS_DYNAMIC</li>
									<li>BINDING_SET_1_PARAM_0</li>
									<li>BINDING_DEC_0</li>
									<li>BINDING_DEC_0_EVENT_ID</li>
									<li>BINDING_DEC_0_EVENT_ID_ONLY</li>
									<li>BINDING_DEC_0_PARAM_0_IS_DYNAMIC</li>
									<li>BINDING_DEC_0_PARAM_0 (using INCR_CODE_ELEVATOR_DOWN)</li>
									<li>BINDING_DEC_1</li>
									<li>BINDING_DEC_1_EVENT_ID</li>
									<li>BINDING_DEC_1_EVENT_ID_ONLY</li>
									<li>BINDING_DEC_1_PARAM_0_IS_DYNAMIC</li>
									<li>BINDING_DEC_1_PARAM_0 (using INCR_CODE_ELEV_DOWN)</li>
									<li>BINDING_INC_0</li>
									<li>BINDING_INC_0_EVENT_ID</li>
									<li>BINDING_INC_0_EVENT_ID_ONLY</li>
									<li>BINDING_INC_0_PARAM_0_IS_DYNAMIC</li>
									<li>BINDING_INC_0_PARAM_0 (using INCR_CODE_ELEVATOR_UP)</li>
									<li>BINDING_INC_1</li>
									<li>BINDING_INC_1_EVENT_ID</li>
									<li>BINDING_INC_1_EVENT_ID_ONLY</li>
									<li>BINDING_INC_1_PARAM_0_IS_DYNAMIC</li>
									<li>BINDING_INC_1_PARAM_0 (using INCR_CODE_ELEV_UP)</li>
								</ul>
							</div>
						</li>
					</ul>
				</div>
				<div class="link_back_container">
					<a href="#top" class="link_back">[Go back to top]</a>
					<a href="..\..\..\..\..\template-explorer\" class="link_back">[Go back to index]</a>
				</div>
			</li>
			<li>
				<h4 id="wt_g3000_esp_roll_control_axis_template">WT_G3000_ESP_Roll_Control_Axis_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_ESP_Roll_Control_Axis_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;IE_NAME&gt;Roll_Control_Axis&lt;/IE_NAME&gt;
		&lt;FORCE_VAR&gt;Esp_Roll_Control_Axis_Force&lt;/FORCE_VAR&gt;
		&lt;INCR_CODE&gt;1028&lt;/INCR_CODE&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Override&quot;&gt;
		&lt;GET_INPUT_CODE&gt;(O:ESP_#IE_NAME#_Input)&lt;/GET_INPUT_CODE&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_TAS&quot;/&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
			&lt;ID&gt;AILERONS_LEFT&lt;/ID&gt;
			&lt;INCR_CODE&gt;#INCR_CODE_TAS#&lt;/INCR_CODE&gt;
		&lt;/UseParametersFn&gt;
		&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
			&lt;ID&gt;AILERON_LEFT&lt;/ID&gt;
			&lt;INCR_CODE&gt;#INCR_CODE_TAS#&lt;/INCR_CODE&gt;
		&lt;/UseParametersFn&gt;
		&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
			&lt;ID&gt;AILERONS_RIGHT&lt;/ID&gt;
			&lt;INCR_CODE&gt;#INCR_CODE_TAS#&lt;/INCR_CODE&gt;
		&lt;/UseParametersFn&gt;
		&lt;UseParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
			&lt;ID&gt;AILERON_RIGHT&lt;/ID&gt;
			&lt;INCR_CODE&gt;#INCR_CODE_TAS#&lt;/INCR_CODE&gt;
		&lt;/UseParametersFn&gt;
	&lt;/Parameters&gt;
	&lt;UseTemplate Name=&quot;WT_G3000_ESP_Control_Axis_Template&quot;&gt;
		&lt;SET_CONTROL_AXIS_CODE&gt;neg (&amp;gt;K:AILERON_SET)&lt;/SET_CONTROL_AXIS_CODE&gt;
		&lt;BINDING_SET_0&gt;AILERON_SET&lt;/BINDING_SET_0&gt;
		&lt;BINDING_SET_0_EVENT_ID&gt;AILERON_SET&lt;/BINDING_SET_0_EVENT_ID&gt;
		&lt;BINDING_SET_0_EVENT_ID_ONLY&gt;True&lt;/BINDING_SET_0_EVENT_ID_ONLY&gt;
		&lt;BINDING_SET_0_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_SET_0_PARAM_0_IS_DYNAMIC&gt;
		&lt;BINDING_SET_0_PARAM_0&gt;p1 neg&lt;/BINDING_SET_0_PARAM_0&gt;
		&lt;BINDING_SET_1&gt;AXIS_AILERONS_SET&lt;/BINDING_SET_1&gt;
		&lt;BINDING_SET_1_EVENT_ID&gt;AXIS_AILERONS_SET&lt;/BINDING_SET_1_EVENT_ID&gt;
		&lt;BINDING_SET_1_EVENT_ID_ONLY&gt;True&lt;/BINDING_SET_1_EVENT_ID_ONLY&gt;
		&lt;BINDING_SET_1_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_SET_1_PARAM_0_IS_DYNAMIC&gt;
		&lt;BINDING_SET_1_PARAM_0&gt;p1 neg&lt;/BINDING_SET_1_PARAM_0&gt;
		&lt;BINDING_SET_2&gt;CENTER_AILER_RUDDER&lt;/BINDING_SET_2&gt;
		&lt;BINDING_SET_2_EVENT_ID&gt;CENTER_AILER_RUDDER&lt;/BINDING_SET_2_EVENT_ID&gt;
		&lt;BINDING_SET_2_EVENT_ID_ONLY&gt;True&lt;/BINDING_SET_2_EVENT_ID_ONLY&gt;
		&lt;BINDING_SET_2_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_SET_2_PARAM_0_IS_DYNAMIC&gt;
		&lt;BINDING_SET_2_PARAM_0&gt;0 (&amp;gt;K:RUDDER_SET) p1 neg&lt;/BINDING_SET_2_PARAM_0&gt;
		&lt;BINDING_DEC_0&gt;AILERONS_LEFT&lt;/BINDING_DEC_0&gt;
		&lt;BINDING_DEC_0_EVENT_ID&gt;AILERONS_LEFT&lt;/BINDING_DEC_0_EVENT_ID&gt;
		&lt;BINDING_DEC_0_EVENT_ID_ONLY&gt;True&lt;/BINDING_DEC_0_EVENT_ID_ONLY&gt;
		&lt;BINDING_DEC_0_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_DEC_0_PARAM_0_IS_DYNAMIC&gt;
		&lt;BINDING_DEC_0_PARAM_0&gt;#INCR_CODE_AILERONS_LEFT#&lt;/BINDING_DEC_0_PARAM_0&gt;
		&lt;BINDING_DEC_1&gt;AILERON_LEFT&lt;/BINDING_DEC_1&gt;
		&lt;BINDING_DEC_1_EVENT_ID&gt;AILERON_LEFT&lt;/BINDING_DEC_1_EVENT_ID&gt;
		&lt;BINDING_DEC_1_EVENT_ID_ONLY&gt;True&lt;/BINDING_DEC_1_EVENT_ID_ONLY&gt;
		&lt;BINDING_DEC_1_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_DEC_1_PARAM_0_IS_DYNAMIC&gt;
		&lt;BINDING_DEC_1_PARAM_0&gt;#INCR_CODE_AILERON_LEFT#&lt;/BINDING_DEC_1_PARAM_0&gt;
		&lt;BINDING_INC_0&gt;AILERONS_RIGHT&lt;/BINDING_INC_0&gt;
		&lt;BINDING_INC_0_EVENT_ID&gt;AILERONS_RIGHT&lt;/BINDING_INC_0_EVENT_ID&gt;
		&lt;BINDING_INC_0_EVENT_ID_ONLY&gt;True&lt;/BINDING_INC_0_EVENT_ID_ONLY&gt;
		&lt;BINDING_INC_0_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_INC_0_PARAM_0_IS_DYNAMIC&gt;
		&lt;BINDING_INC_0_PARAM_0&gt;#INCR_CODE_AILERONS_RIGHT#&lt;/BINDING_INC_0_PARAM_0&gt;
		&lt;BINDING_INC_1&gt;AILERON_RIGHT&lt;/BINDING_INC_1&gt;
		&lt;BINDING_INC_1_EVENT_ID&gt;AILERON_RIGHT&lt;/BINDING_INC_1_EVENT_ID&gt;
		&lt;BINDING_INC_1_EVENT_ID_ONLY&gt;True&lt;/BINDING_INC_1_EVENT_ID_ONLY&gt;
		&lt;BINDING_INC_1_PARAM_0_IS_DYNAMIC&gt;True&lt;/BINDING_INC_1_PARAM_0_IS_DYNAMIC&gt;
		&lt;BINDING_INC_1_PARAM_0&gt;#INCR_CODE_AILERON_RIGHT#&lt;/BINDING_INC_1_PARAM_0&gt;
	&lt;/UseTemplate&gt;
&lt;/Template&gt;
</div>
				<p class="mb_params">Parameters initialization:</p>
				<ul>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>IE_NAME</li>
								<li>FORCE_VAR</li>
								<li>INCR_CODE</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersOverride">Override</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>GET_INPUT_CODE (using IE_NAME)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">ParametersFn used:</p>
							<ul>
								<li>
									<a href="#wt_g3000_esp_adjust_input_incr_param_from_tas">WT_G3000_ESP_Adjust_Input_Incr_Param_From_TAS</a>
								</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">ParametersFn used:</p>
							<ul>
								<li>
									<a href="#wt_g3000_esp_adjust_input_incr_param_from_timing">WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing</a>
									<div>
										<p class="mb_params">Parameters set:</p>
										<ul>
											<li>ID</li>
											<li>INCR_CODE (using INCR_CODE_TAS)</li>
										</ul>
									</div>
								</li>
								<li>
									<a href="#wt_g3000_esp_adjust_input_incr_param_from_timing">WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing</a>
									<div>
										<p class="mb_params">Parameters set:</p>
										<ul>
											<li>ID</li>
											<li>INCR_CODE (using INCR_CODE_TAS)</li>
										</ul>
									</div>
								</li>
								<li>
									<a href="#wt_g3000_esp_adjust_input_incr_param_from_timing">WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing</a>
									<div>
										<p class="mb_params">Parameters set:</p>
										<ul>
											<li>ID</li>
											<li>INCR_CODE (using INCR_CODE_TAS)</li>
										</ul>
									</div>
								</li>
								<li>
									<a href="#wt_g3000_esp_adjust_input_incr_param_from_timing">WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing</a>
									<div>
										<p class="mb_params">Parameters set:</p>
										<ul>
											<li>ID</li>
											<li>INCR_CODE (using INCR_CODE_TAS)</li>
										</ul>
									</div>
								</li>
							</ul>
						</div>
					</li>
				</ul>
				<div>
					<p> </p>
<p class="mb_params">Templates used:</p>
					<ul>
						<li>
							<a href="#wt_g3000_esp_control_axis_template">WT_G3000_ESP_Control_Axis_Template</a>
							<div>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>SET_CONTROL_AXIS_CODE</li>
									<li>BINDING_SET_0</li>
									<li>BINDING_SET_0_EVENT_ID</li>
									<li>BINDING_SET_0_EVENT_ID_ONLY</li>
									<li>BINDING_SET_0_PARAM_0_IS_DYNAMIC</li>
									<li>BINDING_SET_0_PARAM_0</li>
									<li>BINDING_SET_1</li>
									<li>BINDING_SET_1_EVENT_ID</li>
									<li>BINDING_SET_1_EVENT_ID_ONLY</li>
									<li>BINDING_SET_1_PARAM_0_IS_DYNAMIC</li>
									<li>BINDING_SET_1_PARAM_0</li>
									<li>BINDING_SET_2</li>
									<li>BINDING_SET_2_EVENT_ID</li>
									<li>BINDING_SET_2_EVENT_ID_ONLY</li>
									<li>BINDING_SET_2_PARAM_0_IS_DYNAMIC</li>
									<li>BINDING_SET_2_PARAM_0</li>
									<li>BINDING_DEC_0</li>
									<li>BINDING_DEC_0_EVENT_ID</li>
									<li>BINDING_DEC_0_EVENT_ID_ONLY</li>
									<li>BINDING_DEC_0_PARAM_0_IS_DYNAMIC</li>
									<li>BINDING_DEC_0_PARAM_0 (using INCR_CODE_AILERONS_LEFT)</li>
									<li>BINDING_DEC_1</li>
									<li>BINDING_DEC_1_EVENT_ID</li>
									<li>BINDING_DEC_1_EVENT_ID_ONLY</li>
									<li>BINDING_DEC_1_PARAM_0_IS_DYNAMIC</li>
									<li>BINDING_DEC_1_PARAM_0 (using INCR_CODE_AILERON_LEFT)</li>
									<li>BINDING_INC_0</li>
									<li>BINDING_INC_0_EVENT_ID</li>
									<li>BINDING_INC_0_EVENT_ID_ONLY</li>
									<li>BINDING_INC_0_PARAM_0_IS_DYNAMIC</li>
									<li>BINDING_INC_0_PARAM_0 (using INCR_CODE_AILERONS_RIGHT)</li>
									<li>BINDING_INC_1</li>
									<li>BINDING_INC_1_EVENT_ID</li>
									<li>BINDING_INC_1_EVENT_ID_ONLY</li>
									<li>BINDING_INC_1_PARAM_0_IS_DYNAMIC</li>
									<li>BINDING_INC_1_PARAM_0 (using INCR_CODE_AILERON_RIGHT)</li>
								</ul>
							</div>
						</li>
					</ul>
				</div>
				<div class="link_back_container">
					<a href="#top" class="link_back">[Go back to top]</a>
					<a href="..\..\..\..\..\template-explorer\" class="link_back">[Go back to index]</a>
				</div>
			</li>
		</ul>
		<h3>ParametersFn</h3>
		<ul>
			<li>
				<h4 id="wt_g3000_esp_adjust_input_incr_param_from_tas">WT_G3000_ESP_Adjust_Input_Incr_Param_From_TAS</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;ParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_TAS&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;RETURN_PARAM_NAME&gt;INCR_CODE_TAS&lt;/RETURN_PARAM_NAME&gt;
		&lt;INCR_RESP_HALF_TAS&gt;0&lt;/INCR_RESP_HALF_TAS&gt;
		&lt;INCR_RESP_EIGHTH_TAS&gt;0&lt;/INCR_RESP_EIGHTH_TAS&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Override&quot;&gt;
		&lt;Condition&gt;
			&lt;Test&gt;
				&lt;Greater&gt;
					&lt;Number&gt;#INCR_RESP_HALF_TAS#&lt;/Number&gt;
					&lt;Number&gt;0&lt;/Number&gt;
				&lt;/Greater&gt;
			&lt;/Test&gt;
			&lt;True&gt;
				&lt;INCR_TAS_RESP_CODE&gt;
						(A:AIRSPEED TRUE, knots) s0 #INCR_RESP_HALF_TAS# &amp;lt; if{
							1 0.5 l0 #INCR_RESP_HALF_TAS# / * -
						} els{
							#INCR_RESP_HALF_TAS# #INCR_RESP_EIGHTH_TAS# &amp;lt; l0 #INCR_RESP_EIGHTH_TAS# &amp;lt; and if{
								0.5 0.375 l0 #INCR_RESP_HALF_TAS# - #INCR_RESP_EIGHTH_TAS# #INCR_RESP_HALF_TAS# - / * -
							} els{
								0.125
							}
						}
					&lt;/INCR_TAS_RESP_CODE&gt;
			&lt;/True&gt;
			&lt;False&gt;
				&lt;INCR_TAS_RESP_CODE&gt;1&lt;/INCR_TAS_RESP_CODE&gt;
			&lt;/False&gt;
		&lt;/Condition&gt;
	&lt;/Parameters&gt;
	&lt;ReturnParameters&gt;
		&lt;#RETURN_PARAM_NAME#&gt;
				#INCR_CODE# #INCR_TAS_RESP_CODE# *
			&lt;/#RETURN_PARAM_NAME#&gt;
	&lt;/ReturnParameters&gt;
&lt;/ParametersFn&gt;
</div>
				<p class="mb_params">Parameters initialization:</p>
				<ul>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>RETURN_PARAM_NAME</li>
								<li>INCR_RESP_HALF_TAS</li>
								<li>INCR_RESP_EIGHTH_TAS</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersOverride">Override</span>
						<div>
							<p class="mb_params">Condition: Test</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: True</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>INCR_TAS_RESP_CODE (using INCR_RESP_HALF_TAS, INCR_RESP_EIGHTH_TAS)</li>
											</ul>
										</div>
									</div>
								</li>
								<li>
									<div>
										<div class="collapsible">Case: False</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>INCR_TAS_RESP_CODE</li>
											</ul>
										</div>
									</div>
								</li>
							</ul>
						</div>
					</li>
				</ul>
				<p class="mb_params">Return parameters:</p>
				<div class="returnParametersContent">
					<div>
						<p class="mb_params">Parameters set:</p>
						<ul>
							<li>#RETURN_PARAM_NAME# (using INCR_CODE, INCR_TAS_RESP_CODE)</li>
						</ul>
					</div>
				</div>
			</li>
			<li>
				<h4 id="wt_g3000_esp_adjust_input_incr_param_from_timing">WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;ParametersFn Name=&quot;WT_G3000_ESP_Adjust_Input_Incr_Param_From_Timing&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;RETURN_PARAM_NAME&gt;INCR_CODE_#ID#&lt;/RETURN_PARAM_NAME&gt;
		&lt;INCR_TIMING_RELEASE_THRESHOLD&gt;0.2&lt;/INCR_TIMING_RELEASE_THRESHOLD&gt;
		&lt;INCR_TIMING_FACTOR_CODE&gt;
				s0 0.5 &amp;lt; if{ 1 } els{ l0 1 &amp;lt; if{ 2 } els{ 4 } }
			&lt;/INCR_TIMING_FACTOR_CODE&gt;
		&lt;INCR_NEUTRAL_FACTOR&gt;4&lt;/INCR_NEUTRAL_FACTOR&gt;
		&lt;INCR_NEUTRAL_EPSILON&gt;16&lt;/INCR_NEUTRAL_EPSILON&gt;
	&lt;/Parameters&gt;
	&lt;ReturnParameters&gt;
		&lt;#RETURN_PARAM_NAME#&gt;
				#INCR_CODE# sp0

				(E:SIMULATION TIME, second) sp1
				(O:#ID#_Has_Last_Event, bool) sp2
				(O:#ID#_Last_Event_Time, second) sp3

				l2 l1 l3 &amp;lt; and if{
					0 s2 (&amp;gt;O:#ID#_Has_Last_Event, bool)
				}

				l2 l1 l3 - #INCR_TIMING_RELEASE_THRESHOLD# &amp;lt;= and if{
					(O:#ID#_Held_Time, second) l1 l3 - + s4 (&amp;gt;O:#ID#_Held_Time, second)
				} els{
					0 s4 (&amp;gt;O:#ID#_Held_Time, second)
				}

				1 (&amp;gt;O:#ID#_Has_Last_Event, bool)
				l1 (&amp;gt;O:#ID#_Last_Event_Time, second)

				l0 #INCR_NEUTRAL_FACTOR# 1 l4 0 == #GET_INPUT_CODE# abs #INCR_NEUTRAL_EPSILON# &amp;lt; and ? * l4 #INCR_TIMING_FACTOR_CODE# *
			&lt;/#RETURN_PARAM_NAME#&gt;
	&lt;/ReturnParameters&gt;
&lt;/ParametersFn&gt;
</div>
				<p class="mb_params">Parameters initialization:</p>
				<ul>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>RETURN_PARAM_NAME (using ID)</li>
								<li>INCR_TIMING_RELEASE_THRESHOLD</li>
								<li>INCR_TIMING_FACTOR_CODE</li>
								<li>INCR_NEUTRAL_FACTOR</li>
								<li>INCR_NEUTRAL_EPSILON</li>
							</ul>
						</div>
					</li>
				</ul>
				<p class="mb_params">Return parameters:</p>
				<div class="returnParametersContent">
					<div>
						<p class="mb_params">Parameters set:</p>
						<ul>
							<li>#RETURN_PARAM_NAME# (using INCR_CODE, ID, INCR_TIMING_RELEASE_THRESHOLD, INCR_NEUTRAL_FACTOR, GET_INPUT_CODE, INCR_NEUTRAL_EPSILON, INCR_TIMING_FACTOR_CODE)</li>
						</ul>
					</div>
				</div>
			</li>
		</ul>
  <p> </p>

