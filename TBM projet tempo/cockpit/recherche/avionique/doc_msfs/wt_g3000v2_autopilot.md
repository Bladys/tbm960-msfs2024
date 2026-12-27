# Autopilot<no value>
<a href="..\..\..\..\..\template-explorer\" class="link_back_header">[Go back to index]</a>
		<h2 id="top">WorkingTitle\GlassCockpit\G3000v2\BehaviorsV1\Autopilot.xml</h2>
		<div class="collapsible">Source XML</div>
		<div class="xmlSource collapsibleContent">&lt;ModelBehaviors&gt;
	&lt;Include ModelBehaviorFile=&quot;Asobo\Generic.xml&quot;/&gt;
	&lt;Include ModelBehaviorFile=&quot;Asobo\Common.xml&quot;/&gt;

	&lt;!-- G3000 HDG Knob --&gt;

	&lt;Template Name=&quot;WT_G3000_Knob_Heading_Template&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;ID&gt;1&lt;/ID&gt;
		&lt;/Parameters&gt;
		&lt;UseTemplate Name=&quot;ASOBO_GT_Helper_Suffix_ID_Appender&quot;&gt;
			&lt;TEMPLATE_TO_CALL&gt;WT_G3000_Knob_Heading_SubTemplate&lt;/TEMPLATE_TO_CALL&gt;
		&lt;/UseTemplate&gt;
	&lt;/Template&gt;

	&lt;Template Name=&quot;WT_G3000_Knob_Heading_SubTemplate&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;ID&gt;1&lt;/ID&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;NODE_ID&gt;AUTOPILOT_Knob_Heading#SUFFIX_ID#&lt;/NODE_ID&gt;
			&lt;PART_ID&gt;AUTOPILOT_Knob_Heading&lt;/PART_ID&gt;
			&lt;KNOB_ID&gt;Heading#SUFFIX_ID#&lt;/KNOB_ID&gt;
			&lt;BTN_ID_EXTERNAL&gt;Heading#SUFFIX_ID#_Sync&lt;/BTN_ID_EXTERNAL&gt;
			&lt;ANIM_NAME&gt;AUTOPILOT_Knob_Heading#SUFFIX_ID#&lt;/ANIM_NAME&gt;

			&lt;COUNT&gt;36&lt;/COUNT&gt;
			&lt;THRESHOLD_X_INPUT&gt;0.01&lt;/THRESHOLD_X_INPUT&gt;
			&lt;THRESHOLD_X_MOUSE&gt;0.001&lt;/THRESHOLD_X_MOUSE&gt;
			&lt;THRESHOLD_INPUT&gt;0.01&lt;/THRESHOLD_INPUT&gt;
			&lt;THRESHOLD_MOUSE&gt;0.001&lt;/THRESHOLD_MOUSE&gt;

			&lt;WWISE_EVENT&gt;autopilot_heading_knob&lt;/WWISE_EVENT&gt;
			&lt;WWISE_EVENT_1&gt;autopilot_knob_push_button_on&lt;/WWISE_EVENT_1&gt;
			&lt;WWISE_EVENT_2&gt;autopilot_knob_push_button_off&lt;/WWISE_EVENT_2&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;ANIM_NAME_KNOB&gt;#ANIM_NAME#&lt;/ANIM_NAME_KNOB&gt;
			&lt;ANIM_NAME_PUSH&gt;AUTOPILOT_Knob_Heading#SUFFIX_ID#_push&lt;/ANIM_NAME_PUSH&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;SET_STATE_EXTERNAL&gt;1 -1 p0 0 &amp;gt; ? sp0 1 (A:AUTOPILOT HEADING LOCK DIR:1, degrees) 1 l0 * + dnor (&amp;gt;K:2:HEADING_BUG_SET)&lt;/SET_STATE_EXTERNAL&gt;
			&lt;PUSH_SET_STATE_EXTERNAL&gt;(&amp;gt;H:Garmin_AP_HDG_Sync)&lt;/PUSH_SET_STATE_EXTERNAL&gt;
		&lt;/Parameters&gt;

		&lt;Component ID=&quot;#NODE_ID#&quot; Node=&quot;#NODE_ID#&quot;&gt;
			&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Push_Event_Only_Template&quot;&gt;
				&lt;BTN_ID&gt;#BTN_ID_EXTERNAL#&lt;/BTN_ID&gt;
				&lt;EVENT_TYPE&gt;PUSH&lt;/EVENT_TYPE&gt;
				&lt;SET_STATE_EXTERNAL&gt;#PUSH_SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_PUSH_HEADING_ACTION_HOLD&lt;/TT_DESCRIPTION_ID&gt;
			&lt;/UseTemplate&gt;
			&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Knob_Template&quot;&gt;
				&lt;SET_STATE_EXTERNAL&gt;#SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_KNOB_HEADING_ACTION_SET_ADJUST&lt;/TT_DESCRIPTION_ID&gt;
				&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_KNOB_HEADING_TITLE&lt;/TOOLTIP_TITLE&gt;
				&lt;FORMAT_VALUE&gt;l0 &apos;%d°&apos; @sprintf&lt;/FORMAT_VALUE&gt;
				&lt;GET_TT_VALUE_STATE&gt;(A:AUTOPILOT HEADING LOCK DIR:1, degrees) sp0&lt;/GET_TT_VALUE_STATE&gt;
			&lt;/UseTemplate&gt;
		&lt;/Component&gt;
	&lt;/Template&gt;

	&lt;!-- G3000 V/S Knob --&gt;
	&lt;Template Name=&quot;WT_G3000_Knob_VerticalSpeed_Template&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;INPUT_EVENT_ID_SOURCE&gt;AUTOPILOT&lt;/INPUT_EVENT_ID_SOURCE&gt;
			&lt;NODE_ID&gt;AUTOPILOT_Knob_VerticalSpeed&lt;/NODE_ID&gt;
			&lt;ANIM_NAME&gt;AUTOPILOT_Knob_VerticalSpeed&lt;/ANIM_NAME&gt;
			&lt;ANIM_NAME_PUSHPULL&gt;AUTOPILOT_Knob_VerticalSpeed_PushPull&lt;/ANIM_NAME_PUSHPULL&gt;
			&lt;Condition Valid=&quot;SEPARATED_INTERACTION&quot;&gt;
				&lt;HITBOX_UP_NODE_ID&gt;AUTOPILOT_Knob_VerticalSpeed_DN&lt;/HITBOX_UP_NODE_ID&gt;
				&lt;HITBOX_DOWN_NODE_ID&gt;AUTOPILOT_Knob_VerticalSpeed_UP&lt;/HITBOX_DOWN_NODE_ID&gt;
			&lt;/Condition&gt;
			&lt;PART_ID&gt;AUTOPILOT_Knob_VerticalSpeed&lt;/PART_ID&gt;
			&lt;WWISE_EVENT&gt;autopilot_verticalspeed_knob&lt;/WWISE_EVENT&gt;
			&lt;WWISE_EVENT_1&gt;autopilot_knob_push_button_on&lt;/WWISE_EVENT_1&gt;
			&lt;WWISE_EVENT_2&gt;autopilot_knob_push_button_off&lt;/WWISE_EVENT_2&gt;
			&lt;COUNT&gt;36&lt;/COUNT&gt;

			&lt;MAX_PITCH&gt;25&lt;/MAX_PITCH&gt;
			&lt;MACH_INCREMENT&gt;1&lt;/MACH_INCREMENT&gt;
			&lt;SPEED_INCREMENT&gt;1&lt;/SPEED_INCREMENT&gt;
			&lt;VS_INCREMENT&gt;100&lt;/VS_INCREMENT&gt;
			&lt;PITCH_INCREMENT&gt;0.2&lt;/PITCH_INCREMENT&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;VS_INDEX&gt;1&lt;/VS_INDEX&gt;
			&lt;FORMAT_VS_VALUE&gt;l0 &apos;%d ft/min&apos; @sprintf&lt;/FORMAT_VS_VALUE&gt;
			&lt;FORMAT_PITCH_VALUE&gt;l0 &apos;%.1f°&apos; @sprintf&lt;/FORMAT_PITCH_VALUE&gt;
			&lt;FORMAT_SPEED_VALUE&gt;l0 &apos;%d kt&apos; @sprintf&lt;/FORMAT_SPEED_VALUE&gt;
			&lt;FORMAT_MACH_VALUE&gt;l0 &apos;M%.3f&apos; @sprintf&lt;/FORMAT_MACH_VALUE&gt;

			&lt;Switch&gt;
				&lt;Case Valid=&quot;UP_DEC_DN_INC&quot;&gt;
					&lt;CLOCKWISE_DIR&gt;INC&lt;/CLOCKWISE_DIR&gt;
					&lt;ANTICLOCKWISE_DIR&gt;DEC&lt;/ANTICLOCKWISE_DIR&gt;
					&lt;CLOCKWISE_DIR_PITCH&gt;UP&lt;/CLOCKWISE_DIR_PITCH&gt;
					&lt;ANTICLOCKWISE_DIR_PITCH&gt;DN&lt;/ANTICLOCKWISE_DIR_PITCH&gt;
					&lt;Condition Check=&quot;UP_DEC_DN_INC&quot; Match=&quot;INVERT_ANIM&quot;&gt;
						&lt;INVERT_ANIM&gt;True&lt;/INVERT_ANIM&gt;
					&lt;/Condition&gt;
					&lt;INCREMENT_SIGN&gt;1&lt;/INCREMENT_SIGN&gt;
				&lt;/Case&gt;
				&lt;Default&gt;
					&lt;CLOCKWISE_DIR&gt;DEC&lt;/CLOCKWISE_DIR&gt;
					&lt;ANTICLOCKWISE_DIR&gt;INC&lt;/ANTICLOCKWISE_DIR&gt;
					&lt;CLOCKWISE_DIR_PITCH&gt;DN&lt;/CLOCKWISE_DIR_PITCH&gt;
					&lt;ANTICLOCKWISE_DIR_PITCH&gt;UP&lt;/ANTICLOCKWISE_DIR_PITCH&gt;
					&lt;INCREMENT_SIGN&gt;-1&lt;/INCREMENT_SIGN&gt;
				&lt;/Default&gt;
			&lt;/Switch&gt;
			&lt;SWITCH_DIRECTION&gt;Vertical&lt;/SWITCH_DIRECTION&gt;
			&lt;THRESHOLD_Y_MOUSE&gt;0.005&lt;/THRESHOLD_Y_MOUSE&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;Condition&gt;
				&lt;Test&gt;
					&lt;Or&gt;
						&lt;Arg Check=&quot;HITBOX_UP_NODE_ID&quot;/&gt;
						&lt;Arg Check=&quot;HITBOX_DOWN_NODE_ID&quot;/&gt;
					&lt;/Or&gt;
				&lt;/Test&gt;
				&lt;True&gt;
					&lt;SEPARATED_INTERACTION&gt;True&lt;/SEPARATED_INTERACTION&gt;
				&lt;/True&gt;
			&lt;/Condition&gt;

			&lt;Condition Check=&quot;NO_SPEED&quot;&gt;
				&lt;True&gt;
					&lt;CHECK_SPEED_CODE&gt;0&lt;/CHECK_SPEED_CODE&gt;
				&lt;/True&gt;
				&lt;False&gt;
					&lt;CHECK_SPEED_CODE&gt;(A:AUTOPILOT FLIGHT LEVEL CHANGE, Bool)&lt;/CHECK_SPEED_CODE&gt;
				&lt;/False&gt;
			&lt;/Condition&gt;

			&lt;Condition Check=&quot;NO_PITCH&quot;&gt;
				&lt;True&gt;
					&lt;CHECK_PITCH_CODE&gt;0&lt;/CHECK_PITCH_CODE&gt;
				&lt;/True&gt;
				&lt;False&gt;
					&lt;CHECK_PITCH_CODE&gt;(A:AUTOPILOT PITCH HOLD, Bool)&lt;/CHECK_PITCH_CODE&gt;
				&lt;/False&gt;
			&lt;/Condition&gt;

			&lt;Condition Check=&quot;NO_VS&quot;&gt;
				&lt;True&gt;
					&lt;CHECK_VS_CODE&gt;0&lt;/CHECK_VS_CODE&gt;
				&lt;/True&gt;
				&lt;False&gt;
					&lt;CHECK_VS_CODE&gt;(A:AUTOPILOT VERTICAL HOLD:#VS_INDEX#, Bool)&lt;/CHECK_VS_CODE&gt;
				&lt;/False&gt;
			&lt;/Condition&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;KNOB_ID&gt;VerticalSpeed&lt;/KNOB_ID&gt;
			&lt;SET_STATE_EXTERNAL&gt;
				1 -1 p0 0 &amp;gt; ? #INCREMENT_SIGN# * sp0
				#CHECK_SPEED_CODE# if{
					(A:AUTOPILOT MANAGED SPEED IN MACH, Bool) if{
						(A:AUTOPILOT MACH HOLD VAR, number) 100 * #MACH_INCREMENT# l0 * - 0 max (&amp;gt;K:AP_MACH_VAR_SET)
					} els{
						(A:AUTOPILOT AIRSPEED HOLD VAR, knot) #SPEED_INCREMENT# l0 * - 0 max (&amp;gt;K:AP_SPD_VAR_SET)
					}
				} els{
					#CHECK_VS_CODE# if{
						#VS_INDEX# (A:AUTOPILOT VERTICAL HOLD VAR:#VS_INDEX#, feet per minute) #VS_INCREMENT# l0 * + (&amp;gt;K:2:AP_VS_VAR_SET_ENGLISH)
					} els{
						#CHECK_PITCH_CODE# if{
							(A:AUTOPILOT PITCH HOLD REF, degrees) #PITCH_INCREMENT# l0 * - #MAX_PITCH# / 1 min -1 max 16384 * (&amp;gt;K:AP_PITCH_REF_SET)
						}
					}
				}
			&lt;/SET_STATE_EXTERNAL&gt;

			&lt;TT_DESCRIPTION_IS_DYNAMIC&gt;True&lt;/TT_DESCRIPTION_IS_DYNAMIC&gt;
			&lt;TT_DESCRIPTION&gt;
				#CHECK_SPEED_CODE# if{
					(R:1:@TT_Package.AUTOPILOT_KNOB_SPEEDMACH_ACTION)
				} els{
					#CHECK_VS_CODE# if{
						(R:1:@TT_Package.AUTOPILOT_KNOB_VERTICALSPEED_ACTION_SET)
					} els{
						#CHECK_PITCH_CODE# if{
							(R:1:INPUT.KEY_AP_PITCH_REF_SET_DESC)
						} els{
							(R:1:@TT_Package.GT_STATE_NA)
						}
					}
				}
			&lt;/TT_DESCRIPTION&gt;
			&lt;TT_VALUE_IS_DYNAMIC&gt;True&lt;/TT_VALUE_IS_DYNAMIC&gt;
			&lt;TT_VALUE&gt;
				#CHECK_SPEED_CODE# if{
					(A:AUTOPILOT MANAGED SPEED IN MACH, Bool) if{
						(A:AUTOPILOT MACH HOLD VAR, number) sp0 #FORMAT_MACH_VALUE#
					} els{
						(A:AUTOPILOT AIRSPEED HOLD VAR, knot) sp0 #FORMAT_SPEED_VALUE#
					}
				} els{
					#CHECK_VS_CODE# if{
						(A:AUTOPILOT VERTICAL HOLD VAR:#VS_INDEX#, feet per minute) sp0 #FORMAT_VS_VALUE#
					} els{
						#CHECK_PITCH_CODE# if{
							(A:AUTOPILOT PITCH HOLD REF, degrees) sp0 #FORMAT_PITCH_VALUE#
						} els{
							(R:1:@TT_Package.GT_STATE_NA)
						}
					}
				}
			&lt;/TT_VALUE&gt;
		&lt;/Parameters&gt;

		&lt;Switch&gt;
			&lt;Case Valid=&quot;SEPARATED_INTERACTION&quot;&gt;
				&lt;Component ID=&quot;#NODE_ID#&quot;&gt;
					&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Knob_Template&quot;&gt;
						&lt;TEMPLATE_VARIANT&gt;_SeparatedInteraction&lt;/TEMPLATE_VARIANT&gt;
						&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_KNOB_VERTICALSPEED_ACTION_SET&lt;/TT_DESCRIPTION_ID&gt;
						&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_KNOB_VERTICALSPEED_TITLE&lt;/TOOLTIP_TITLE&gt;
						&lt;INTERACTION_AXIS&gt;Y&lt;/INTERACTION_AXIS&gt;
						&lt;TT_ICON&gt;MOVE_AXIS_Y&lt;/TT_ICON&gt;
					&lt;/UseTemplate&gt;
				&lt;/Component&gt;
			&lt;/Case&gt;
			&lt;Default&gt;
				&lt;Component ID=&quot;#NODE_ID#&quot; Node=&quot;#NODE_ID#&quot;&gt;
					&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Knob_Template&quot;&gt;
						&lt;IS_WHEEL&gt;True&lt;/IS_WHEEL&gt;
						&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_KNOB_VERTICALSPEED_ACTION_SET&lt;/TT_DESCRIPTION_ID&gt;
						&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_KNOB_VERTICALSPEED_TITLE&lt;/TOOLTIP_TITLE&gt;
					&lt;/UseTemplate&gt;
				&lt;/Component&gt;
			&lt;/Default&gt;
		&lt;/Switch&gt;
	&lt;/Template&gt;

	&lt;!-- G3000 Speed Knob --&gt;

	&lt;Template Name=&quot;WT_G3000_Knob_Speed_Template&quot;&gt;
		&lt;!-- Uses SpeedMachFunctionnality with an added switch for controlling managed/selected --&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;ANIM_NAME_KNOB&gt;AUTOPILOT_Knob_Speed&lt;/ANIM_NAME_KNOB&gt;
			&lt;ANIM_NAME_MODE&gt;AUTOPILOT_Knob_Speed_Mode&lt;/ANIM_NAME_MODE&gt;
			&lt;ANIM_NAME_PUSH&gt;AUTOPILOT_Knob_Speed_Push&lt;/ANIM_NAME_PUSH&gt;
			&lt;NODE_ID_KNOB&gt;AUTOPILOT_Knob_Speed&lt;/NODE_ID_KNOB&gt;
			&lt;NODE_ID_MODE&gt;AUTOPILOT_Knob_Speed_Mode&lt;/NODE_ID_MODE&gt;
			&lt;PART_ID&gt;AUTOPILOT_Knob_Speed&lt;/PART_ID&gt;
			&lt;WWISE_EVENT_SPEED_KNOB&gt;autopilot_speed_knob&lt;/WWISE_EVENT_SPEED_KNOB&gt;
			&lt;WWISE_EVENT_1_SPEED_KNOB&gt;autopilot_knob_push_button_on&lt;/WWISE_EVENT_1_SPEED_KNOB&gt;
			&lt;WWISE_EVENT_2_SPEED_KNOB&gt;autopilot_knob_push_button_off&lt;/WWISE_EVENT_2_SPEED_KNOB&gt;
			&lt;WWISE_EVENT_1_MODE_SWITCH&gt;autopilot_switch_on&lt;/WWISE_EVENT_1_MODE_SWITCH&gt;
			&lt;WWISE_EVENT_2_MODE_SWITCH&gt;autopilot_switch_off&lt;/WWISE_EVENT_2_MODE_SWITCH&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;THRESHOLD_X_INPUT&gt;0.05&lt;/THRESHOLD_X_INPUT&gt;
			&lt;THRESHOLD_X_MOUSE&gt;0.005&lt;/THRESHOLD_X_MOUSE&gt;
		&lt;/Parameters&gt;

		&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Knob_SpeedMach_Template&quot;&gt;
			&lt;NODE_ID&gt;#NODE_ID_KNOB#&lt;/NODE_ID&gt;
			&lt;WWISE_EVENT&gt;#WWISE_EVENT_SPEED_KNOB#&lt;/WWISE_EVENT&gt;
			&lt;COUNT&gt;36&lt;/COUNT&gt;
			&lt;WWISE_EVENT_1&gt;#WWISE_EVENT_1_SPEED_KNOB#&lt;/WWISE_EVENT_1&gt;
			&lt;WWISE_EVENT_2&gt;#WWISE_EVENT_2_SPEED_KNOB#&lt;/WWISE_EVENT_2&gt;
			&lt;TYPE&gt;PUSH&lt;/TYPE&gt;
			&lt;SPEED_SET_CONDITION&gt;(L:XMLVAR_SpeedIsManuallySet)&lt;/SPEED_SET_CONDITION&gt;
			&lt;ON_SPEED_PUSH&gt;(A:AUTOPILOT MANAGED SPEED IN MACH, Bool) (&amp;gt;L:XMLVAR_AirSpeedIsInMach)&lt;/ON_SPEED_PUSH&gt;
		&lt;/UseTemplate&gt;

		&lt;Condition Valid=&quot;SPEED_MODE_ALWAYS_ON&quot;&gt;
			&lt;True&gt;
				&lt;UseTemplate Name=&quot;ASOBO_GT_Update&quot;&gt;
					&lt;FREQUENCY&gt;1&lt;/FREQUENCY&gt;
					&lt;UPDATE_CODE&gt;
						(A:AUTOPILOT FLIGHT LEVEL CHANGE, Bool) ! if{
						(L:XMLVAR_AirSpeedIsInMach) if{
						(&amp;gt;K:AP_MACH_ON)
						} els{
						(&amp;gt;K:AP_AIRSPEED_ON)
						}
						}
					&lt;/UPDATE_CODE&gt;
				&lt;/UseTemplate&gt;
			&lt;/True&gt;
		&lt;/Condition&gt;

		&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Base_Template&quot;&gt;
			&lt;NODE_ID&gt;#NODE_ID_MODE#&lt;/NODE_ID&gt;
			&lt;INTERACTION_TYPE&gt;Knob&lt;/INTERACTION_TYPE&gt;
			&lt;KNOB_TYPE&gt;X_STATES&lt;/KNOB_TYPE&gt;
			&lt;NUM_STATES&gt;2&lt;/NUM_STATES&gt;
			&lt;ANIM_NAME&gt;#ANIM_NAME_MODE#&lt;/ANIM_NAME&gt;
			&lt;ANIM_LAG&gt;300&lt;/ANIM_LAG&gt;
			&lt;WWISE_EVENT_1&gt;#WWISE_EVENT_1_MODE_SWITCH#&lt;/WWISE_EVENT_1&gt;
			&lt;WWISE_EVENT_2&gt;#WWISE_EVENT_2_MODE_SWITCH#&lt;/WWISE_EVENT_2&gt;
			&lt;NORMALIZED_TIME_1&gt;0.1&lt;/NORMALIZED_TIME_1&gt;
			&lt;NORMALIZED_TIME_2&gt;0.9&lt;/NORMALIZED_TIME_2&gt;
			&lt;IE_NAME&gt;Speed_Mode&lt;/IE_NAME&gt;
			&lt;LOCAL_VAR_TO_WATCH_0&gt;XMLVAR_SpeedIsManuallySet&lt;/LOCAL_VAR_TO_WATCH_0&gt;
			&lt;STR_STATE_ON&gt;Manual&lt;/STR_STATE_ON&gt;
			&lt;STR_STATE_OFF&gt;FMS&lt;/STR_STATE_OFF&gt;
			&lt;SET_STATE_ON&gt;1 (&amp;gt;L:XMLVAR_SpeedIsManuallySet)&lt;/SET_STATE_ON&gt;
			&lt;SET_STATE_OFF&gt;0 (&amp;gt;L:XMLVAR_SpeedIsManuallySet)&lt;/SET_STATE_OFF&gt;
			&lt;TT_VALUE_ON&gt;(R:1:@TT_Package.GT_STATE_MANUAL)&lt;/TT_VALUE_ON&gt;
			&lt;TT_VALUE_OFF&gt;(R:1:@TT_Package.GT_STATE_FMS)&lt;/TT_VALUE_OFF&gt;
			&lt;GET_STATE_EXTERNAL&gt;(L:XMLVAR_SpeedIsManuallySet) sp0&lt;/GET_STATE_EXTERNAL&gt;
			&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_PUSH_SPEEDMODE_TITLE&lt;/TOOLTIP_TITLE&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_PUSH_SPEEDMODE_ACTION_SET&lt;/TT_DESCRIPTION_ID&gt;
		&lt;/UseTemplate&gt;
	&lt;/Template&gt;

	&lt;!-- G3000 Altitude Select Knob --&gt;

	&lt;Template Name=&quot;WT_G3000_Knob_Altitude_Template&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;ID&gt;1&lt;/ID&gt;
		&lt;/Parameters&gt;
		&lt;UseTemplate Name=&quot;ASOBO_GT_Helper_Suffix_ID_Appender&quot;&gt;
			&lt;TEMPLATE_TO_CALL&gt;WT_G3000_Knob_Altitude_SubTemplate&lt;/TEMPLATE_TO_CALL&gt;
		&lt;/UseTemplate&gt;
	&lt;/Template&gt;

	&lt;Template Name=&quot;WT_G3000_Knob_Altitude_SubTemplate&quot;&gt;
		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;Condition Check=&quot;PUSH&quot;&gt;
				&lt;TYPE&gt;PUSH&lt;/TYPE&gt;
			&lt;/Condition&gt;
		&lt;/Parameters&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;INPUT_EVENT_ID_SOURCE&gt;AUTOPILOT&lt;/INPUT_EVENT_ID_SOURCE&gt;
			&lt;PART_ID&gt;AUTOPILOT_Knob_Altitude&lt;/PART_ID&gt;
			&lt;Condition Check=&quot;INCREMENT&quot;&gt;
				&lt;True&gt;
					&lt;NODE_ID&gt;AUTOPILOT_Knob_Altitude_#INCREMENT##SUFFIX_ID#&lt;/NODE_ID&gt;
					&lt;ANIM_NAME&gt;AUTOPILOT_Knob_Altitude_#INCREMENT##SUFFIX_ID#&lt;/ANIM_NAME&gt;
					&lt;Condition Check=&quot;TYPE&quot; Match=&quot;PUSH&quot;&gt;
						&lt;ANIM_NAME_KNOB&gt;AUTOPILOT_Knob_Altitude_#INCREMENT##SUFFIX_ID#&lt;/ANIM_NAME_KNOB&gt;
						&lt;ANIM_NAME_PUSH&gt;AUTOPILOT_Knob_Altitude_#INCREMENT#_Push#SUFFIX_ID#&lt;/ANIM_NAME_PUSH&gt;
					&lt;/Condition&gt;
					&lt;WWISE_EVENT&gt;autopilot_altitude_#INCREMENT#_knob&lt;/WWISE_EVENT&gt;
					&lt;COUNT&gt;36&lt;/COUNT&gt;
					&lt;THRESHOLD_INPUT&gt;0.0001&lt;/THRESHOLD_INPUT&gt;
					&lt;THRESHOLD_MOUSE&gt;0.003&lt;/THRESHOLD_MOUSE&gt;
					&lt;INCREMENT_IN_KNOB_ID/&gt;
				&lt;/True&gt;
				&lt;False&gt;
					&lt;IS_DYN_INCREMENT&gt;True&lt;/IS_DYN_INCREMENT&gt;
					&lt;Condition Check=&quot;INCREMENT&quot;&gt;
						&lt;False&gt;
							&lt;INCREMENT_VAR&gt;XMLVAR_Autopilot_Altitude_Increment&lt;/INCREMENT_VAR&gt;
						&lt;/False&gt;
					&lt;/Condition&gt;
					&lt;INCREMENT&gt;(L:XMLVAR_Autopilot_Altitude_Increment)&lt;/INCREMENT&gt;
					&lt;SET_INCREMENT&gt;(&amp;gt;L:XMLVAR_Autopilot_Altitude_Increment)&lt;/SET_INCREMENT&gt;
					&lt;DYN_INCREMENT_INIT&gt;100&lt;/DYN_INCREMENT_INIT&gt;
					&lt;NODE_ID&gt;AUTOPILOT_Knob_Altitude#SUFFIX_ID#&lt;/NODE_ID&gt;
					&lt;ANIM_NAME&gt;AUTOPILOT_Knob_Altitude#SUFFIX_ID#&lt;/ANIM_NAME&gt;
					&lt;WWISE_EVENT&gt;autopilot_altitude_knob&lt;/WWISE_EVENT&gt;
					&lt;COUNT&gt;36&lt;/COUNT&gt;
					&lt;THRESHOLD_X_INPUT&gt;0.05&lt;/THRESHOLD_X_INPUT&gt;
					&lt;THRESHOLD_X_MOUSE&gt;0.01&lt;/THRESHOLD_X_MOUSE&gt;
					&lt;Switch Param=&quot;TYPE&quot;&gt;
						&lt;Case Value=&quot;PUSH&quot;&gt;
							&lt;ANIM_NAME_KNOB&gt;AUTOPILOT_Knob_Altitude#SUFFIX_ID#&lt;/ANIM_NAME_KNOB&gt;
							&lt;ANIM_NAME_PUSH&gt;AUTOPILOT_Knob_Altitude_Push#SUFFIX_ID#&lt;/ANIM_NAME_PUSH&gt;
							&lt;ALT_PUSH_TYPE&gt;ALT_SYNC&lt;/ALT_PUSH_TYPE&gt;
						&lt;/Case&gt;
					&lt;/Switch&gt;
				&lt;/False&gt;
			&lt;/Condition&gt;
			&lt;ALT_LOCK_INDEX&gt;0&lt;/ALT_LOCK_INDEX&gt;
			&lt;WWISE_EVENT_1&gt;autopilot_knob_push_button_on&lt;/WWISE_EVENT_1&gt;
			&lt;NORMALIZED_TIME_1&gt;0.1&lt;/NORMALIZED_TIME_1&gt;
			&lt;WWISE_EVENT_2&gt;autopilot_knob_push_button_off&lt;/WWISE_EVENT_2&gt;
			&lt;NORMALIZED_TIME_2&gt;0.3&lt;/NORMALIZED_TIME_2&gt;
			&lt;Switch Param=&quot;ALT_PUSH_TYPE&quot;&gt;
				&lt;Case Value=&quot;ALT_FINE_TUNE&quot;&gt;
					&lt;FINE_TUNE_INCREMENT&gt;100&lt;/FINE_TUNE_INCREMENT&gt;
				&lt;/Case&gt;
			&lt;/Switch&gt;
		&lt;/Parameters&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;Condition Check=&quot;INCREMENT_IN_KNOB_ID&quot;&gt;
				&lt;True&gt;
					&lt;KNOB_ID&gt;Altitude_#INCREMENT#&lt;/KNOB_ID&gt;
				&lt;/True&gt;
				&lt;False&gt;
					&lt;KNOB_ID&gt;Altitude&lt;/KNOB_ID&gt;
				&lt;/False&gt;
			&lt;/Condition&gt;
			&lt;SET_STATE_EXTERNAL&gt;
				p0 0 &amp;gt; if{
					#ALT_LOCK_INDEX# #INCREMENT# (&amp;gt;K:2:AP_ALT_VAR_INC)
				} els{
					#ALT_LOCK_INDEX# #INCREMENT# (&amp;gt;K:2:AP_ALT_VAR_DEC)
				}
			&lt;/SET_STATE_EXTERNAL&gt;
			&lt;Switch Param=&quot;TYPE&quot;&gt;
				&lt;Case Value=&quot;PUSH&quot;&gt;
					&lt;ADDITIONAL_EVENT_TYPE&gt;PUSH&lt;/ADDITIONAL_EVENT_TYPE&gt;
					&lt;Switch Param=&quot;ALT_PUSH_TYPE&quot;&gt;
						&lt;Case Value=&quot;ALT_SYNC&quot;&gt;
							&lt;BTN_ID_EXTERNAL&gt;Altitude_Sync&lt;/BTN_ID_EXTERNAL&gt;
							&lt;BTN_SET_STATE_EXTERNAL&gt;(A:INDICATED ALTITUDE, feet) (&amp;gt;K:AP_ALT_VAR_SET_ENGLISH)&lt;/BTN_SET_STATE_EXTERNAL&gt;
							&lt;TT_DESCRIPTION_ID_BTN&gt;@TT_Package.AUTOPILOT_KNOB_ALTITUDESELECTED_ACTION_PUSH&lt;/TT_DESCRIPTION_ID_BTN&gt;
						&lt;/Case&gt;
						&lt;Case Value=&quot;ALT_FINE_TUNE&quot;&gt;
							&lt;BTN_ID_EXTERNAL&gt;Altitude_Fine_Tune&lt;/BTN_ID_EXTERNAL&gt;
							&lt;BTN_SET_STATE_EXTERNAL&gt;#FINE_TUNE_INCREMENT# #DYN_INCREMENT_INIT# #INCREMENT# #FINE_TUNE_INCREMENT# != ? #SET_INCREMENT#&lt;/BTN_SET_STATE_EXTERNAL&gt;
							&lt;TT_DESCRIPTION_ID_BTN&gt;@TT_Package.AUTOPILOT_KNOB_ALTITUDE_INCREMENT_ACTION&lt;/TT_DESCRIPTION_ID_BTN&gt;
							&lt;PUSH_ANIM_HANDLED_SEPARATELY&gt;True&lt;/PUSH_ANIM_HANDLED_SEPARATELY&gt;
							&lt;BTN_ANIM_CODE&gt;#INCREMENT# #FINE_TUNE_INCREMENT# == 100 *&lt;/BTN_ANIM_CODE&gt;
							&lt;BTN_LOCAL_VAR_TO_WATCH_0&gt;#INCREMENT_VAR#&lt;/BTN_LOCAL_VAR_TO_WATCH_0&gt;
							&lt;BTN_VALUE_CODE&gt;#INCREMENT# #FINE_TUNE_INCREMENT# ==&lt;/BTN_VALUE_CODE&gt;
							&lt;BTN_TT_VALUE_ON&gt;&apos;100&apos;&lt;/BTN_TT_VALUE_ON&gt;
							&lt;BTN_TT_VALUE_OFF&gt;&apos;1000&apos;&lt;/BTN_TT_VALUE_OFF&gt;
						&lt;/Case&gt;
					&lt;/Switch&gt;
				&lt;/Case&gt;
			&lt;/Switch&gt;
		&lt;/Parameters&gt;
		&lt;Component ID=&quot;#NODE_ID#&quot; Node=&quot;#NODE_ID#&quot;&gt;
			&lt;Condition Valid=&quot;IS_DYN_INCREMENT&quot;&gt;
				&lt;UseTemplate Name=&quot;ASOBO_GT_Update&quot;&gt;
					&lt;UPDATE_ONCE&gt;True&lt;/UPDATE_ONCE&gt;
					&lt;UPDATE_CODE&gt;#DYN_INCREMENT_INIT# #SET_INCREMENT#&lt;/UPDATE_CODE&gt;
				&lt;/UseTemplate&gt;
			&lt;/Condition&gt;
			&lt;Switch Param=&quot;ADDITIONAL_EVENT_TYPE&quot;&gt;
				&lt;Case Value=&quot;PUSH_PULL&quot;&gt;
					&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Push_Event_Only_Template&quot;&gt;
						&lt;BTN_ID&gt;#BTN_ID_PULL#&lt;/BTN_ID&gt;
						&lt;EVENT_TYPE&gt;PULL&lt;/EVENT_TYPE&gt;
						&lt;SET_STATE_EXTERNAL&gt;#PULL_SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
						&lt;TT_DESCRIPTION_ID&gt;#TT_DESCRIPTION_ID_PULL#&lt;/TT_DESCRIPTION_ID&gt;
						&lt;Condition Valid=&quot;TT_DESCRIPTION_ID_PULL_IS_DYNAMIC&quot;&gt;
							&lt;TT_DESCRIPTION_IS_DYNAMIC&gt;#TT_DESCRIPTION_ID_PULL_IS_DYNAMIC#&lt;/TT_DESCRIPTION_IS_DYNAMIC&gt;
						&lt;/Condition&gt;
					&lt;/UseTemplate&gt;
					&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Push_Event_Only_Template&quot;&gt;
						&lt;BTN_ID&gt;#BTN_ID_PUSH#&lt;/BTN_ID&gt;
						&lt;EVENT_TYPE&gt;PUSH&lt;/EVENT_TYPE&gt;
						&lt;SET_STATE_EXTERNAL&gt;#PUSH_SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
						&lt;TT_DESCRIPTION_ID&gt;#TT_DESCRIPTION_ID_PUSH#&lt;/TT_DESCRIPTION_ID&gt;
						&lt;Condition Valid=&quot;TT_DESCRIPTION_ID_PUSH_IS_DYNAMIC&quot;&gt;
							&lt;TT_DESCRIPTION_IS_DYNAMIC&gt;#TT_DESCRIPTION_ID_PUSH_IS_DYNAMIC#&lt;/TT_DESCRIPTION_IS_DYNAMIC&gt;
						&lt;/Condition&gt;
					&lt;/UseTemplate&gt;
				&lt;/Case&gt;
				&lt;Case Value=&quot;PUSH&quot;&gt;
					&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Push_Event_Only_Template&quot;&gt;
						&lt;BTN_ID&gt;#BTN_ID_EXTERNAL#&lt;/BTN_ID&gt;
						&lt;EVENT_TYPE&gt;PUSH&lt;/EVENT_TYPE&gt;
						&lt;SET_STATE_EXTERNAL&gt;#BTN_SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
						&lt;TT_DESCRIPTION_ID&gt;#TT_DESCRIPTION_ID_BTN#&lt;/TT_DESCRIPTION_ID&gt;
						&lt;Condition NotEmpty=&quot;BTN_VALUE_CODE&quot;&gt;
							&lt;VALUE_CODE&gt;#BTN_VALUE_CODE#&lt;/VALUE_CODE&gt;
							&lt;TT_VALUE&gt;#BTN_VALUE_CODE# if{ #BTN_TT_VALUE_ON# } els{ #BTN_TT_VALUE_OFF# }&lt;/TT_VALUE&gt;
							&lt;TT_VALUE_IS_DYNAMIC&gt;True&lt;/TT_VALUE_IS_DYNAMIC&gt;
						&lt;/Condition&gt;
						&lt;Condition NotEmpty=&quot;BTN_LOCAL_VAR_TO_WATCH_0&quot;&gt;
							&lt;LOCAL_VAR_TO_WATCH_0&gt;#BTN_LOCAL_VAR_TO_WATCH_0#&lt;/LOCAL_VAR_TO_WATCH_0&gt;
						&lt;/Condition&gt;
					&lt;/UseTemplate&gt;
					&lt;Condition NotEmpty=&quot;PUSH_ANIM_HANDLED_SEPARATELY&quot;&gt;
						&lt;UseTemplate Name=&quot;ASOBO_GT_Anim_Code&quot;&gt;
							&lt;ANIM_CODE&gt;#BTN_ANIM_CODE#&lt;/ANIM_CODE&gt;
							&lt;ANIM_NAME&gt;#ANIM_NAME_PUSH#&lt;/ANIM_NAME&gt;
							&lt;ANIM_LAG&gt;100&lt;/ANIM_LAG&gt;
						&lt;/UseTemplate&gt;
					&lt;/Condition&gt;
				&lt;/Case&gt;
			&lt;/Switch&gt;
			&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Knob_Template&quot;&gt;
				&lt;BINDING_INC_0&gt;Inc_Event&lt;/BINDING_INC_0&gt;
				&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
				&lt;BINDING_INC_0_EVENT_ID&gt;AP_ALT_VAR_INC&lt;/BINDING_INC_0_EVENT_ID&gt;
				&lt;BINDING_INC_0_EVENT_ID_ONLY&gt;True&lt;/BINDING_INC_0_EVENT_ID_ONLY&gt;

				&lt;BINDING_DEC_0&gt;Dec_Event&lt;/BINDING_DEC_0&gt;
				&lt;BINDING_DEC_0_PARAM_0&gt;1&lt;/BINDING_DEC_0_PARAM_0&gt;
				&lt;BINDING_DEC_0_EVENT_ID&gt;AP_ALT_VAR_DEC&lt;/BINDING_DEC_0_EVENT_ID&gt;
				&lt;BINDING_DEC_0_EVENT_ID_ONLY&gt;True&lt;/BINDING_DEC_0_EVENT_ID_ONLY&gt;

				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_KNOB_ALTITUDESELECTED_ACTION_ADJUST&lt;/TT_DESCRIPTION_ID&gt;
				&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_KNOB_ALTITUDESELECTED_TITLE&lt;/TOOLTIP_TITLE&gt;
				&lt;GET_TT_VALUE_STATE&gt;(A:AUTOPILOT ALTITUDE LOCK VAR:#ALT_LOCK_INDEX#, feet) sp0&lt;/GET_TT_VALUE_STATE&gt;
				&lt;FORMAT_VALUE&gt;l0 &apos;%d ft&apos; @sprintf&lt;/FORMAT_VALUE&gt;
				&lt;Switch Param=&quot;ADDITIONAL_EVENT_TYPE&quot;&gt;
					&lt;Case Value=&quot;PUSH_PULL&quot;&gt;
						&lt;TEMPLATE_VARIANT&gt;_PushPull&lt;/TEMPLATE_VARIANT&gt;
						&lt;PULL_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_PULL#_#DEFAULT_BINDING_STR#)&lt;/PULL_CODE&gt;
						&lt;PUSH_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_PUSH#_#DEFAULT_BINDING_STR#)&lt;/PUSH_CODE&gt;
						&lt;TOOLTIP_ENTRY_1&gt;#INPUT_EVENT_ID_SOURCE#_#BTN_ID_PULL#&lt;/TOOLTIP_ENTRY_1&gt;
						&lt;TOOLTIP_ENTRY_2&gt;#INPUT_EVENT_ID_SOURCE#_#BTN_ID_PUSH#&lt;/TOOLTIP_ENTRY_2&gt;
					&lt;/Case&gt;
				&lt;/Switch&gt;
			&lt;/UseTemplate&gt;
			&lt;Condition Check=&quot;EMISSIVE_KNOB&quot;&gt;
				&lt;UseTemplate Name=&quot;ASOBO_GT_Emissive_Gauge&quot;/&gt;
			&lt;/Condition&gt;
		&lt;/Component&gt;
	&lt;/Template&gt;

	&lt;!-- G3000 Autopilot Approach Button --&gt;

	&lt;Template Name=&quot;WT_G3000_Push_Autopilot_Nav_Template&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;DEFAULT_NAME&gt;Navigation&lt;/DEFAULT_NAME&gt;
			&lt;GET_STATE_EXTERNAL&gt;(L:WTAP_Garmin_Nav_Mode_On, Bool) sp0&lt;/GET_STATE_EXTERNAL&gt;
			&lt;EMISSIVE_CODE_ACTIVE&gt;(L:WTAP_Garmin_Nav_Mode_On, Bool)&lt;/EMISSIVE_CODE_ACTIVE&gt;
			&lt;LOCAL_VAR_TO_WATCH_0&gt;WTAP_Garmin_Nav_Mode_On&lt;/LOCAL_VAR_TO_WATCH_0&gt;
		&lt;/Parameters&gt;

		&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Push_Template&quot;&gt;
			&lt;SIM_STATE_IS_ON_EXTERNAL&gt;l0&lt;/SIM_STATE_IS_ON_EXTERNAL&gt;
			&lt;SET_STATE_EXTERNAL&gt;(&amp;gt;K:AP_NAV1_HOLD)&lt;/SET_STATE_EXTERNAL&gt;
			&lt;BTN_ID&gt;NAV_Mode&lt;/BTN_ID&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_PUSH_NAVIGATION_ACTION_SET&lt;/TT_DESCRIPTION_ID&gt;
			&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_PUSH_NAVIGATION_TITLE&lt;/TOOLTIP_TITLE&gt;
		&lt;/UseTemplate&gt;
	&lt;/Template&gt;

	&lt;Template Name=&quot;WT_G3000_Push_Autopilot_Approach_Template&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;DEFAULT_NAME&gt;Approach&lt;/DEFAULT_NAME&gt;
			&lt;GET_STATE_EXTERNAL&gt;(L:WTAP_Garmin_Approach_Mode_On, Bool) sp0&lt;/GET_STATE_EXTERNAL&gt;
			&lt;EMISSIVE_CODE_ACTIVE&gt;(L:WTAP_Garmin_Approach_Mode_On, Bool)&lt;/EMISSIVE_CODE_ACTIVE&gt;
			&lt;LOCAL_VAR_TO_WATCH_0&gt;WTAP_Garmin_Approach_Mode_On&lt;/LOCAL_VAR_TO_WATCH_0&gt;
		&lt;/Parameters&gt;

		&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Push_Template&quot;&gt;
			&lt;SIM_STATE_IS_ON_EXTERNAL&gt;l0&lt;/SIM_STATE_IS_ON_EXTERNAL&gt;
			&lt;SET_STATE_EXTERNAL&gt;(&amp;gt;K:AP_APR_HOLD)&lt;/SET_STATE_EXTERNAL&gt;
			&lt;BTN_ID&gt;Approach_Button&lt;/BTN_ID&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_PUSH_APPROACH_ACTION&lt;/TT_DESCRIPTION_ID&gt;
			&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_PUSH_APPROACH_TITLE&lt;/TOOLTIP_TITLE&gt;
		&lt;/UseTemplate&gt;
	&lt;/Template&gt;

	&lt;!-- G3000 TO/GA button --&gt;

	&lt;Template Name=&quot;WT_G3000_Button_Toga_Template&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;ID&gt;1&lt;/ID&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;BTN_ID&gt;TOGA_#ID#&lt;/BTN_ID&gt;
			&lt;NODE_ID&gt;ENGINE_Push_TOGA_#ID#&lt;/NODE_ID&gt;
			&lt;ANIM_NAME&gt;ENGINE_Push_TOGA_#ID#&lt;/ANIM_NAME&gt;
			&lt;PART_ID&gt;ENGINE_Push_TOGA&lt;/PART_ID&gt;

			&lt;VAR_NAME&gt;WT_TOGA_ACTIVE&lt;/VAR_NAME&gt;

			&lt;WWISE_EVENT_1&gt;engine_toga_switch_on&lt;/WWISE_EVENT_1&gt;
			&lt;NORMALIZED_TIME_1&gt;0.1&lt;/NORMALIZED_TIME_1&gt;
			&lt;WWISE_EVENT_2&gt;engine_toga_switch_off&lt;/WWISE_EVENT_2&gt;
			&lt;NORMALIZED_TIME_2&gt;0.5&lt;/NORMALIZED_TIME_2&gt;

			&lt;TOOLTIP_TITLE&gt;@TT_Package.ENGINE_PUSH_TOGA_TITLE&lt;/TOOLTIP_TITLE&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.ENGINE_PUSH_TOGA_ACTION&lt;/TT_DESCRIPTION_ID&gt;
		&lt;/Parameters&gt;

		&lt;Component ID=&quot;#NODE_ID#&quot; Node=&quot;#NODE_ID#&quot;&gt;
			&lt;Parameters Type=&quot;Override&quot;&gt;
				&lt;TOOLTIP_ENTRY_0&gt;ENGINE_#BTN_ID#&lt;/TOOLTIP_ENTRY_0&gt;
			&lt;/Parameters&gt;

			&lt;UseInputEvent ID=&quot;ENGINE&quot;&gt;
				&lt;SET_STATE_EXTERNAL&gt;(&amp;gt;K:AUTO_THROTTLE_TO_GA) (L:#VAR_NAME#, Bool) (&amp;gt;O:ENGINE_#BTN_ID#_Position)&lt;/SET_STATE_EXTERNAL&gt;
				&lt;GET_STATE_EXTERNAL&gt;(L:#VAR_NAME#, Bool) sp0&lt;/GET_STATE_EXTERNAL&gt;
				&lt;SIM_STATE_IS_ON_EXTERNAL&gt;l0&lt;/SIM_STATE_IS_ON_EXTERNAL&gt;
				&lt;LOCAL_VAR_TO_WATCH_0&gt;#VAR_NAME#&lt;/LOCAL_VAR_TO_WATCH_0&gt;
			&lt;/UseInputEvent&gt;

			&lt;UseTemplate Name=&quot;ASOBO_GT_Push_Button&quot;&gt;
				&lt;LEFT_SINGLE_CODE&gt;(&amp;gt;B:ENGINE_#BTN_ID#_Toggle)&lt;/LEFT_SINGLE_CODE&gt;
			&lt;/UseTemplate&gt;
		&lt;/Component&gt;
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
				ModelBehaviorFile: 
				<a href="../../../../../asobo/common/">Asobo\Common.xml</a>
			</li>
		</ul>
		<h3>Templates</h3>
		<div class="collapsible">Template list</div>
		<div class="collapsibleContent">
			<ol class="minitoc-list">
				<li>
					<a href="#wt_g3000_knob_heading_template">WT_G3000_Knob_Heading_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_knob_heading_subtemplate">WT_G3000_Knob_Heading_SubTemplate </a>
				</li>
				<li>
					<a href="#wt_g3000_knob_verticalspeed_template">WT_G3000_Knob_VerticalSpeed_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_knob_speed_template">WT_G3000_Knob_Speed_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_knob_altitude_template">WT_G3000_Knob_Altitude_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_knob_altitude_subtemplate">WT_G3000_Knob_Altitude_SubTemplate </a>
				</li>
				<li>
					<a href="#wt_g3000_push_autopilot_nav_template">WT_G3000_Push_Autopilot_Nav_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_push_autopilot_approach_template">WT_G3000_Push_Autopilot_Approach_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_button_toga_template">WT_G3000_Button_Toga_Template </a>
				</li>
			</ol>
		</div>
		<ul>
			<li>
				<h4 id="wt_g3000_knob_heading_template">WT_G3000_Knob_Heading_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_Knob_Heading_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;ID&gt;1&lt;/ID&gt;
	&lt;/Parameters&gt;
	&lt;UseTemplate Name=&quot;ASOBO_GT_Helper_Suffix_ID_Appender&quot;&gt;
		&lt;TEMPLATE_TO_CALL&gt;WT_G3000_Knob_Heading_SubTemplate&lt;/TEMPLATE_TO_CALL&gt;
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
								<li>ID</li>
							</ul>
						</div>
					</li>
				</ul>
				<div>
					<p> </p>
<p class="mb_params">Templates used:</p>
					<ul>
						<li>
							<span>ASOBO_GT_Helper_Suffix_ID_Appender</span>
							<div>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>TEMPLATE_TO_CALL</li>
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
				<h4 id="wt_g3000_knob_heading_subtemplate">WT_G3000_Knob_Heading_SubTemplate</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_Knob_Heading_SubTemplate&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;ID&gt;1&lt;/ID&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;NODE_ID&gt;AUTOPILOT_Knob_Heading#SUFFIX_ID#&lt;/NODE_ID&gt;
		&lt;PART_ID&gt;AUTOPILOT_Knob_Heading&lt;/PART_ID&gt;
		&lt;KNOB_ID&gt;Heading#SUFFIX_ID#&lt;/KNOB_ID&gt;
		&lt;BTN_ID_EXTERNAL&gt;Heading#SUFFIX_ID#_Sync&lt;/BTN_ID_EXTERNAL&gt;
		&lt;ANIM_NAME&gt;AUTOPILOT_Knob_Heading#SUFFIX_ID#&lt;/ANIM_NAME&gt;
		&lt;COUNT&gt;36&lt;/COUNT&gt;
		&lt;THRESHOLD_X_INPUT&gt;0.01&lt;/THRESHOLD_X_INPUT&gt;
		&lt;THRESHOLD_X_MOUSE&gt;0.001&lt;/THRESHOLD_X_MOUSE&gt;
		&lt;THRESHOLD_INPUT&gt;0.01&lt;/THRESHOLD_INPUT&gt;
		&lt;THRESHOLD_MOUSE&gt;0.001&lt;/THRESHOLD_MOUSE&gt;
		&lt;WWISE_EVENT&gt;autopilot_heading_knob&lt;/WWISE_EVENT&gt;
		&lt;WWISE_EVENT_1&gt;autopilot_knob_push_button_on&lt;/WWISE_EVENT_1&gt;
		&lt;WWISE_EVENT_2&gt;autopilot_knob_push_button_off&lt;/WWISE_EVENT_2&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;ANIM_NAME_KNOB&gt;#ANIM_NAME#&lt;/ANIM_NAME_KNOB&gt;
		&lt;ANIM_NAME_PUSH&gt;AUTOPILOT_Knob_Heading#SUFFIX_ID#_push&lt;/ANIM_NAME_PUSH&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;SET_STATE_EXTERNAL&gt;1 -1 p0 0 &amp;gt; ? sp0 1 (A:AUTOPILOT HEADING LOCK DIR:1, degrees) 1 l0 * + dnor (&amp;gt;K:2:HEADING_BUG_SET)&lt;/SET_STATE_EXTERNAL&gt;
		&lt;PUSH_SET_STATE_EXTERNAL&gt;(&amp;gt;H:Garmin_AP_HDG_Sync)&lt;/PUSH_SET_STATE_EXTERNAL&gt;
	&lt;/Parameters&gt;
	&lt;Component ID=&quot;#NODE_ID#&quot; Node=&quot;#NODE_ID#&quot;&gt;
		&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Push_Event_Only_Template&quot;&gt;
			&lt;BTN_ID&gt;#BTN_ID_EXTERNAL#&lt;/BTN_ID&gt;
			&lt;EVENT_TYPE&gt;PUSH&lt;/EVENT_TYPE&gt;
			&lt;SET_STATE_EXTERNAL&gt;#PUSH_SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_PUSH_HEADING_ACTION_HOLD&lt;/TT_DESCRIPTION_ID&gt;
		&lt;/UseTemplate&gt;
		&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Knob_Template&quot;&gt;
			&lt;SET_STATE_EXTERNAL&gt;#SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_KNOB_HEADING_ACTION_SET_ADJUST&lt;/TT_DESCRIPTION_ID&gt;
			&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_KNOB_HEADING_TITLE&lt;/TOOLTIP_TITLE&gt;
			&lt;FORMAT_VALUE&gt;l0 &amp;apos;%d°&amp;apos; @sprintf&lt;/FORMAT_VALUE&gt;
			&lt;GET_TT_VALUE_STATE&gt;(A:AUTOPILOT HEADING LOCK DIR:1, degrees) sp0&lt;/GET_TT_VALUE_STATE&gt;
		&lt;/UseTemplate&gt;
	&lt;/Component&gt;
&lt;/Template&gt;
</div>
				<p class="mb_params">Parameters initialization:</p>
				<ul>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>ID</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>NODE_ID (using SUFFIX_ID)</li>
								<li>PART_ID</li>
								<li>KNOB_ID (using SUFFIX_ID)</li>
								<li>BTN_ID_EXTERNAL (using SUFFIX_ID)</li>
								<li>ANIM_NAME (using SUFFIX_ID)</li>
								<li>COUNT</li>
								<li>THRESHOLD_X_INPUT</li>
								<li>THRESHOLD_X_MOUSE</li>
								<li>THRESHOLD_INPUT</li>
								<li>THRESHOLD_MOUSE</li>
								<li>WWISE_EVENT</li>
								<li>WWISE_EVENT_1</li>
								<li>WWISE_EVENT_2</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>ANIM_NAME_KNOB (using ANIM_NAME)</li>
								<li>ANIM_NAME_PUSH (using SUFFIX_ID)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>SET_STATE_EXTERNAL</li>
								<li>PUSH_SET_STATE_EXTERNAL</li>
							</ul>
						</div>
					</li>
				</ul>
				<div>
					<p class="mb_params">Parameters read:</p>
					<ul>
						<li>NODE_ID</li>
					</ul>
					<p class="mb_params">Components:</p>
					<ul>
						<li>
							<span>#NODE_ID# (Node: #NODE_ID#)</span>
							<div>
								<p> </p>
<p class="mb_params">Templates used:</p>
								<ul>
									<li>
										<span>ASOBO_AUTOPILOT_Push_Event_Only_Template</span>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>BTN_ID (using BTN_ID_EXTERNAL)</li>
												<li>EVENT_TYPE</li>
												<li>SET_STATE_EXTERNAL (using PUSH_SET_STATE_EXTERNAL)</li>
												<li>TT_DESCRIPTION_ID</li>
											</ul>
										</div>
									</li>
									<li>
										<span>ASOBO_AUTOPILOT_Knob_Template</span>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>SET_STATE_EXTERNAL (using SET_STATE_EXTERNAL)</li>
												<li>TT_DESCRIPTION_ID</li>
												<li>TOOLTIP_TITLE</li>
												<li>FORMAT_VALUE</li>
												<li>GET_TT_VALUE_STATE</li>
											</ul>
										</div>
									</li>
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
				<h4 id="wt_g3000_knob_verticalspeed_template">WT_G3000_Knob_VerticalSpeed_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_Knob_VerticalSpeed_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;INPUT_EVENT_ID_SOURCE&gt;AUTOPILOT&lt;/INPUT_EVENT_ID_SOURCE&gt;
		&lt;NODE_ID&gt;AUTOPILOT_Knob_VerticalSpeed&lt;/NODE_ID&gt;
		&lt;ANIM_NAME&gt;AUTOPILOT_Knob_VerticalSpeed&lt;/ANIM_NAME&gt;
		&lt;ANIM_NAME_PUSHPULL&gt;AUTOPILOT_Knob_VerticalSpeed_PushPull&lt;/ANIM_NAME_PUSHPULL&gt;
		&lt;Condition Valid=&quot;SEPARATED_INTERACTION&quot;&gt;
			&lt;HITBOX_UP_NODE_ID&gt;AUTOPILOT_Knob_VerticalSpeed_DN&lt;/HITBOX_UP_NODE_ID&gt;
			&lt;HITBOX_DOWN_NODE_ID&gt;AUTOPILOT_Knob_VerticalSpeed_UP&lt;/HITBOX_DOWN_NODE_ID&gt;
		&lt;/Condition&gt;
		&lt;PART_ID&gt;AUTOPILOT_Knob_VerticalSpeed&lt;/PART_ID&gt;
		&lt;WWISE_EVENT&gt;autopilot_verticalspeed_knob&lt;/WWISE_EVENT&gt;
		&lt;WWISE_EVENT_1&gt;autopilot_knob_push_button_on&lt;/WWISE_EVENT_1&gt;
		&lt;WWISE_EVENT_2&gt;autopilot_knob_push_button_off&lt;/WWISE_EVENT_2&gt;
		&lt;COUNT&gt;36&lt;/COUNT&gt;
		&lt;MAX_PITCH&gt;25&lt;/MAX_PITCH&gt;
		&lt;MACH_INCREMENT&gt;1&lt;/MACH_INCREMENT&gt;
		&lt;SPEED_INCREMENT&gt;1&lt;/SPEED_INCREMENT&gt;
		&lt;VS_INCREMENT&gt;100&lt;/VS_INCREMENT&gt;
		&lt;PITCH_INCREMENT&gt;0.2&lt;/PITCH_INCREMENT&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;VS_INDEX&gt;1&lt;/VS_INDEX&gt;
		&lt;FORMAT_VS_VALUE&gt;l0 &amp;apos;%d ft/min&amp;apos; @sprintf&lt;/FORMAT_VS_VALUE&gt;
		&lt;FORMAT_PITCH_VALUE&gt;l0 &amp;apos;%.1f°&amp;apos; @sprintf&lt;/FORMAT_PITCH_VALUE&gt;
		&lt;FORMAT_SPEED_VALUE&gt;l0 &amp;apos;%d kt&amp;apos; @sprintf&lt;/FORMAT_SPEED_VALUE&gt;
		&lt;FORMAT_MACH_VALUE&gt;l0 &amp;apos;M%.3f&amp;apos; @sprintf&lt;/FORMAT_MACH_VALUE&gt;
		&lt;Switch&gt;
			&lt;Case Valid=&quot;UP_DEC_DN_INC&quot;&gt;
				&lt;CLOCKWISE_DIR&gt;INC&lt;/CLOCKWISE_DIR&gt;
				&lt;ANTICLOCKWISE_DIR&gt;DEC&lt;/ANTICLOCKWISE_DIR&gt;
				&lt;CLOCKWISE_DIR_PITCH&gt;UP&lt;/CLOCKWISE_DIR_PITCH&gt;
				&lt;ANTICLOCKWISE_DIR_PITCH&gt;DN&lt;/ANTICLOCKWISE_DIR_PITCH&gt;
				&lt;Condition Check=&quot;UP_DEC_DN_INC&quot; Match=&quot;INVERT_ANIM&quot;&gt;
					&lt;INVERT_ANIM&gt;True&lt;/INVERT_ANIM&gt;
				&lt;/Condition&gt;
				&lt;INCREMENT_SIGN&gt;1&lt;/INCREMENT_SIGN&gt;
			&lt;/Case&gt;
			&lt;Default&gt;
				&lt;CLOCKWISE_DIR&gt;DEC&lt;/CLOCKWISE_DIR&gt;
				&lt;ANTICLOCKWISE_DIR&gt;INC&lt;/ANTICLOCKWISE_DIR&gt;
				&lt;CLOCKWISE_DIR_PITCH&gt;DN&lt;/CLOCKWISE_DIR_PITCH&gt;
				&lt;ANTICLOCKWISE_DIR_PITCH&gt;UP&lt;/ANTICLOCKWISE_DIR_PITCH&gt;
				&lt;INCREMENT_SIGN&gt;-1&lt;/INCREMENT_SIGN&gt;
			&lt;/Default&gt;
		&lt;/Switch&gt;
		&lt;SWITCH_DIRECTION&gt;Vertical&lt;/SWITCH_DIRECTION&gt;
		&lt;THRESHOLD_Y_MOUSE&gt;0.005&lt;/THRESHOLD_Y_MOUSE&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Override&quot;&gt;
		&lt;Condition&gt;
			&lt;Test&gt;
				&lt;Or&gt;
					&lt;Arg Check=&quot;HITBOX_UP_NODE_ID&quot;/&gt;
					&lt;Arg Check=&quot;HITBOX_DOWN_NODE_ID&quot;/&gt;
				&lt;/Or&gt;
			&lt;/Test&gt;
			&lt;True&gt;
				&lt;SEPARATED_INTERACTION&gt;True&lt;/SEPARATED_INTERACTION&gt;
			&lt;/True&gt;
		&lt;/Condition&gt;
		&lt;Condition Check=&quot;NO_SPEED&quot;&gt;
			&lt;True&gt;
				&lt;CHECK_SPEED_CODE&gt;0&lt;/CHECK_SPEED_CODE&gt;
			&lt;/True&gt;
			&lt;False&gt;
				&lt;CHECK_SPEED_CODE&gt;(A:AUTOPILOT FLIGHT LEVEL CHANGE, Bool)&lt;/CHECK_SPEED_CODE&gt;
			&lt;/False&gt;
		&lt;/Condition&gt;
		&lt;Condition Check=&quot;NO_PITCH&quot;&gt;
			&lt;True&gt;
				&lt;CHECK_PITCH_CODE&gt;0&lt;/CHECK_PITCH_CODE&gt;
			&lt;/True&gt;
			&lt;False&gt;
				&lt;CHECK_PITCH_CODE&gt;(A:AUTOPILOT PITCH HOLD, Bool)&lt;/CHECK_PITCH_CODE&gt;
			&lt;/False&gt;
		&lt;/Condition&gt;
		&lt;Condition Check=&quot;NO_VS&quot;&gt;
			&lt;True&gt;
				&lt;CHECK_VS_CODE&gt;0&lt;/CHECK_VS_CODE&gt;
			&lt;/True&gt;
			&lt;False&gt;
				&lt;CHECK_VS_CODE&gt;(A:AUTOPILOT VERTICAL HOLD:#VS_INDEX#, Bool)&lt;/CHECK_VS_CODE&gt;
			&lt;/False&gt;
		&lt;/Condition&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;KNOB_ID&gt;VerticalSpeed&lt;/KNOB_ID&gt;
		&lt;SET_STATE_EXTERNAL&gt;
				1 -1 p0 0 &amp;gt; ? #INCREMENT_SIGN# * sp0
				#CHECK_SPEED_CODE# if{
					(A:AUTOPILOT MANAGED SPEED IN MACH, Bool) if{
						(A:AUTOPILOT MACH HOLD VAR, number) 100 * #MACH_INCREMENT# l0 * - 0 max (&amp;gt;K:AP_MACH_VAR_SET)
					} els{
						(A:AUTOPILOT AIRSPEED HOLD VAR, knot) #SPEED_INCREMENT# l0 * - 0 max (&amp;gt;K:AP_SPD_VAR_SET)
					}
				} els{
					#CHECK_VS_CODE# if{
						#VS_INDEX# (A:AUTOPILOT VERTICAL HOLD VAR:#VS_INDEX#, feet per minute) #VS_INCREMENT# l0 * + (&amp;gt;K:2:AP_VS_VAR_SET_ENGLISH)
					} els{
						#CHECK_PITCH_CODE# if{
							(A:AUTOPILOT PITCH HOLD REF, degrees) #PITCH_INCREMENT# l0 * - #MAX_PITCH# / 1 min -1 max 16384 * (&amp;gt;K:AP_PITCH_REF_SET)
						}
					}
				}
			&lt;/SET_STATE_EXTERNAL&gt;
		&lt;TT_DESCRIPTION_IS_DYNAMIC&gt;True&lt;/TT_DESCRIPTION_IS_DYNAMIC&gt;
		&lt;TT_DESCRIPTION&gt;
				#CHECK_SPEED_CODE# if{
					(R:1:@TT_Package.AUTOPILOT_KNOB_SPEEDMACH_ACTION)
				} els{
					#CHECK_VS_CODE# if{
						(R:1:@TT_Package.AUTOPILOT_KNOB_VERTICALSPEED_ACTION_SET)
					} els{
						#CHECK_PITCH_CODE# if{
							(R:1:INPUT.KEY_AP_PITCH_REF_SET_DESC)
						} els{
							(R:1:@TT_Package.GT_STATE_NA)
						}
					}
				}
			&lt;/TT_DESCRIPTION&gt;
		&lt;TT_VALUE_IS_DYNAMIC&gt;True&lt;/TT_VALUE_IS_DYNAMIC&gt;
		&lt;TT_VALUE&gt;
				#CHECK_SPEED_CODE# if{
					(A:AUTOPILOT MANAGED SPEED IN MACH, Bool) if{
						(A:AUTOPILOT MACH HOLD VAR, number) sp0 #FORMAT_MACH_VALUE#
					} els{
						(A:AUTOPILOT AIRSPEED HOLD VAR, knot) sp0 #FORMAT_SPEED_VALUE#
					}
				} els{
					#CHECK_VS_CODE# if{
						(A:AUTOPILOT VERTICAL HOLD VAR:#VS_INDEX#, feet per minute) sp0 #FORMAT_VS_VALUE#
					} els{
						#CHECK_PITCH_CODE# if{
							(A:AUTOPILOT PITCH HOLD REF, degrees) sp0 #FORMAT_PITCH_VALUE#
						} els{
							(R:1:@TT_Package.GT_STATE_NA)
						}
					}
				}
			&lt;/TT_VALUE&gt;
	&lt;/Parameters&gt;
	&lt;Switch&gt;
		&lt;Case Valid=&quot;SEPARATED_INTERACTION&quot;&gt;
			&lt;Component ID=&quot;#NODE_ID#&quot;&gt;
				&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Knob_Template&quot;&gt;
					&lt;TEMPLATE_VARIANT&gt;_SeparatedInteraction&lt;/TEMPLATE_VARIANT&gt;
					&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_KNOB_VERTICALSPEED_ACTION_SET&lt;/TT_DESCRIPTION_ID&gt;
					&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_KNOB_VERTICALSPEED_TITLE&lt;/TOOLTIP_TITLE&gt;
					&lt;INTERACTION_AXIS&gt;Y&lt;/INTERACTION_AXIS&gt;
					&lt;TT_ICON&gt;MOVE_AXIS_Y&lt;/TT_ICON&gt;
				&lt;/UseTemplate&gt;
			&lt;/Component&gt;
		&lt;/Case&gt;
		&lt;Default&gt;
			&lt;Component ID=&quot;#NODE_ID#&quot; Node=&quot;#NODE_ID#&quot;&gt;
				&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Knob_Template&quot;&gt;
					&lt;IS_WHEEL&gt;True&lt;/IS_WHEEL&gt;
					&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_KNOB_VERTICALSPEED_ACTION_SET&lt;/TT_DESCRIPTION_ID&gt;
					&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_KNOB_VERTICALSPEED_TITLE&lt;/TOOLTIP_TITLE&gt;
				&lt;/UseTemplate&gt;
			&lt;/Component&gt;
		&lt;/Default&gt;
	&lt;/Switch&gt;
&lt;/Template&gt;
</div>
				<p class="mb_params">Parameters initialization:</p>
				<ul>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>INPUT_EVENT_ID_SOURCE</li>
								<li>NODE_ID</li>
								<li>ANIM_NAME</li>
								<li>ANIM_NAME_PUSHPULL</li>
								<li>PART_ID</li>
								<li>WWISE_EVENT</li>
								<li>WWISE_EVENT_1</li>
								<li>WWISE_EVENT_2</li>
								<li>COUNT</li>
								<li>MAX_PITCH</li>
								<li>MACH_INCREMENT</li>
								<li>SPEED_INCREMENT</li>
								<li>VS_INCREMENT</li>
								<li>PITCH_INCREMENT</li>
							</ul>
							<p class="mb_params">Condition: Valid(SEPARATED_INTERACTION)</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: True</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>HITBOX_UP_NODE_ID</li>
												<li>HITBOX_DOWN_NODE_ID</li>
											</ul>
										</div>
									</div>
								</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>VS_INDEX</li>
								<li>FORMAT_VS_VALUE</li>
								<li>FORMAT_PITCH_VALUE</li>
								<li>FORMAT_SPEED_VALUE</li>
								<li>FORMAT_MACH_VALUE</li>
								<li>SWITCH_DIRECTION</li>
								<li>THRESHOLD_Y_MOUSE</li>
							</ul>
							<p class="mb_params">Condition: Switch</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: Valid(UP_DEC_DN_INC)</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>CLOCKWISE_DIR</li>
												<li>ANTICLOCKWISE_DIR</li>
												<li>CLOCKWISE_DIR_PITCH</li>
												<li>ANTICLOCKWISE_DIR_PITCH</li>
												<li>INCREMENT_SIGN</li>
											</ul>
											<p class="mb_params">Condition: Check(UP_DEC_DN_INC)</p>
											<ul>
												
												<li>
													<div>
														<div class="collapsible">Case: True</div>
														<div class="collapsibleContent">
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>INVERT_ANIM</li>
															</ul>
														</div>
													</div>
												</li>
											</ul>
										</div>
									</div>
								</li>
								<li>
									<div>
										<div class="collapsible">Default case: </div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>CLOCKWISE_DIR</li>
												<li>ANTICLOCKWISE_DIR</li>
												<li>CLOCKWISE_DIR_PITCH</li>
												<li>ANTICLOCKWISE_DIR_PITCH</li>
												<li>INCREMENT_SIGN</li>
											</ul>
										</div>
									</div>
								</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersOverride">Override</span>
						<div>
							<p class="mb_params">Condition: Test(HITBOX_UP_NODE_ID, HITBOX_DOWN_NODE_ID)</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: True</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>SEPARATED_INTERACTION</li>
											</ul>
										</div>
									</div>
								</li>
							</ul>
							<p class="mb_params">Condition: Check(NO_SPEED)</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: True</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>CHECK_SPEED_CODE</li>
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
												<li>CHECK_SPEED_CODE</li>
											</ul>
										</div>
									</div>
								</li>
							</ul>
							<p class="mb_params">Condition: Check(NO_PITCH)</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: True</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>CHECK_PITCH_CODE</li>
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
												<li>CHECK_PITCH_CODE</li>
											</ul>
										</div>
									</div>
								</li>
							</ul>
							<p class="mb_params">Condition: Check(NO_VS)</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: True</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>CHECK_VS_CODE</li>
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
												<li>CHECK_VS_CODE (using VS_INDEX)</li>
											</ul>
										</div>
									</div>
								</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>KNOB_ID</li>
								<li>SET_STATE_EXTERNAL (using INCREMENT_SIGN, CHECK_SPEED_CODE, MACH_INCREMENT, SPEED_INCREMENT, CHECK_VS_CODE, VS_INDEX, VS_INCREMENT, CHECK_PITCH_CODE, PITCH_INCREMENT, MAX_PITCH)</li>
								<li>TT_DESCRIPTION_IS_DYNAMIC</li>
								<li>TT_DESCRIPTION (using CHECK_SPEED_CODE, CHECK_VS_CODE, CHECK_PITCH_CODE)</li>
								<li>TT_VALUE_IS_DYNAMIC</li>
								<li>TT_VALUE (using CHECK_SPEED_CODE, FORMAT_MACH_VALUE, FORMAT_SPEED_VALUE, CHECK_VS_CODE, VS_INDEX, FORMAT_VS_VALUE, CHECK_PITCH_CODE, FORMAT_PITCH_VALUE)</li>
							</ul>
						</div>
					</li>
				</ul>
				<div>
					<p class="mb_params">Condition: Switch</p>
					<ul>
						
						<li>
							<div>
								<div class="collapsible">Case: Valid(SEPARATED_INTERACTION)</div>
								<div class="collapsibleContent">
									<p class="mb_params">Parameters read:</p>
									<ul>
										<li>NODE_ID</li>
									</ul>
									<p class="mb_params">Components:</p>
									<ul>
										<li>
											<span>#NODE_ID#</span>
											<div>
												<p> </p>
<p class="mb_params">Templates used:</p>
												<ul>
													<li>
														<span>ASOBO_AUTOPILOT_Knob_Template</span>
														<div>
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>TEMPLATE_VARIANT</li>
																<li>TT_DESCRIPTION_ID</li>
																<li>TOOLTIP_TITLE</li>
																<li>INTERACTION_AXIS</li>
																<li>TT_ICON</li>
															</ul>
														</div>
													</li>
												</ul>
											</div>
										</li>
									</ul>
								</div>
							</div>
						</li>
						<li>
							<div>
								<div class="collapsible">Default case: </div>
								<div class="collapsibleContent">
									<p class="mb_params">Parameters read:</p>
									<ul>
										<li>NODE_ID</li>
									</ul>
									<p class="mb_params">Components:</p>
									<ul>
										<li>
											<span>#NODE_ID# (Node: #NODE_ID#)</span>
											<div>
												<p> </p>
<p class="mb_params">Templates used:</p>
												<ul>
													<li>
														<span>ASOBO_AUTOPILOT_Knob_Template</span>
														<div>
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>IS_WHEEL</li>
																<li>TT_DESCRIPTION_ID</li>
																<li>TOOLTIP_TITLE</li>
															</ul>
														</div>
													</li>
												</ul>
											</div>
										</li>
									</ul>
								</div>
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
				<h4 id="wt_g3000_knob_speed_template">WT_G3000_Knob_Speed_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_Knob_Speed_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;ANIM_NAME_KNOB&gt;AUTOPILOT_Knob_Speed&lt;/ANIM_NAME_KNOB&gt;
		&lt;ANIM_NAME_MODE&gt;AUTOPILOT_Knob_Speed_Mode&lt;/ANIM_NAME_MODE&gt;
		&lt;ANIM_NAME_PUSH&gt;AUTOPILOT_Knob_Speed_Push&lt;/ANIM_NAME_PUSH&gt;
		&lt;NODE_ID_KNOB&gt;AUTOPILOT_Knob_Speed&lt;/NODE_ID_KNOB&gt;
		&lt;NODE_ID_MODE&gt;AUTOPILOT_Knob_Speed_Mode&lt;/NODE_ID_MODE&gt;
		&lt;PART_ID&gt;AUTOPILOT_Knob_Speed&lt;/PART_ID&gt;
		&lt;WWISE_EVENT_SPEED_KNOB&gt;autopilot_speed_knob&lt;/WWISE_EVENT_SPEED_KNOB&gt;
		&lt;WWISE_EVENT_1_SPEED_KNOB&gt;autopilot_knob_push_button_on&lt;/WWISE_EVENT_1_SPEED_KNOB&gt;
		&lt;WWISE_EVENT_2_SPEED_KNOB&gt;autopilot_knob_push_button_off&lt;/WWISE_EVENT_2_SPEED_KNOB&gt;
		&lt;WWISE_EVENT_1_MODE_SWITCH&gt;autopilot_switch_on&lt;/WWISE_EVENT_1_MODE_SWITCH&gt;
		&lt;WWISE_EVENT_2_MODE_SWITCH&gt;autopilot_switch_off&lt;/WWISE_EVENT_2_MODE_SWITCH&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;THRESHOLD_X_INPUT&gt;0.05&lt;/THRESHOLD_X_INPUT&gt;
		&lt;THRESHOLD_X_MOUSE&gt;0.005&lt;/THRESHOLD_X_MOUSE&gt;
	&lt;/Parameters&gt;
	&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Knob_SpeedMach_Template&quot;&gt;
		&lt;NODE_ID&gt;#NODE_ID_KNOB#&lt;/NODE_ID&gt;
		&lt;WWISE_EVENT&gt;#WWISE_EVENT_SPEED_KNOB#&lt;/WWISE_EVENT&gt;
		&lt;COUNT&gt;36&lt;/COUNT&gt;
		&lt;WWISE_EVENT_1&gt;#WWISE_EVENT_1_SPEED_KNOB#&lt;/WWISE_EVENT_1&gt;
		&lt;WWISE_EVENT_2&gt;#WWISE_EVENT_2_SPEED_KNOB#&lt;/WWISE_EVENT_2&gt;
		&lt;TYPE&gt;PUSH&lt;/TYPE&gt;
		&lt;SPEED_SET_CONDITION&gt;(L:XMLVAR_SpeedIsManuallySet)&lt;/SPEED_SET_CONDITION&gt;
		&lt;ON_SPEED_PUSH&gt;(A:AUTOPILOT MANAGED SPEED IN MACH, Bool) (&amp;gt;L:XMLVAR_AirSpeedIsInMach)&lt;/ON_SPEED_PUSH&gt;
	&lt;/UseTemplate&gt;
	&lt;Condition Valid=&quot;SPEED_MODE_ALWAYS_ON&quot;&gt;
		&lt;True&gt;
			&lt;UseTemplate Name=&quot;ASOBO_GT_Update&quot;&gt;
				&lt;FREQUENCY&gt;1&lt;/FREQUENCY&gt;
				&lt;UPDATE_CODE&gt;
						(A:AUTOPILOT FLIGHT LEVEL CHANGE, Bool) ! if{
						(L:XMLVAR_AirSpeedIsInMach) if{
						(&amp;gt;K:AP_MACH_ON)
						} els{
						(&amp;gt;K:AP_AIRSPEED_ON)
						}
						}
					&lt;/UPDATE_CODE&gt;
			&lt;/UseTemplate&gt;
		&lt;/True&gt;
	&lt;/Condition&gt;
	&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Base_Template&quot;&gt;
		&lt;NODE_ID&gt;#NODE_ID_MODE#&lt;/NODE_ID&gt;
		&lt;INTERACTION_TYPE&gt;Knob&lt;/INTERACTION_TYPE&gt;
		&lt;KNOB_TYPE&gt;X_STATES&lt;/KNOB_TYPE&gt;
		&lt;NUM_STATES&gt;2&lt;/NUM_STATES&gt;
		&lt;ANIM_NAME&gt;#ANIM_NAME_MODE#&lt;/ANIM_NAME&gt;
		&lt;ANIM_LAG&gt;300&lt;/ANIM_LAG&gt;
		&lt;WWISE_EVENT_1&gt;#WWISE_EVENT_1_MODE_SWITCH#&lt;/WWISE_EVENT_1&gt;
		&lt;WWISE_EVENT_2&gt;#WWISE_EVENT_2_MODE_SWITCH#&lt;/WWISE_EVENT_2&gt;
		&lt;NORMALIZED_TIME_1&gt;0.1&lt;/NORMALIZED_TIME_1&gt;
		&lt;NORMALIZED_TIME_2&gt;0.9&lt;/NORMALIZED_TIME_2&gt;
		&lt;IE_NAME&gt;Speed_Mode&lt;/IE_NAME&gt;
		&lt;LOCAL_VAR_TO_WATCH_0&gt;XMLVAR_SpeedIsManuallySet&lt;/LOCAL_VAR_TO_WATCH_0&gt;
		&lt;STR_STATE_ON&gt;Manual&lt;/STR_STATE_ON&gt;
		&lt;STR_STATE_OFF&gt;FMS&lt;/STR_STATE_OFF&gt;
		&lt;SET_STATE_ON&gt;1 (&amp;gt;L:XMLVAR_SpeedIsManuallySet)&lt;/SET_STATE_ON&gt;
		&lt;SET_STATE_OFF&gt;0 (&amp;gt;L:XMLVAR_SpeedIsManuallySet)&lt;/SET_STATE_OFF&gt;
		&lt;TT_VALUE_ON&gt;(R:1:@TT_Package.GT_STATE_MANUAL)&lt;/TT_VALUE_ON&gt;
		&lt;TT_VALUE_OFF&gt;(R:1:@TT_Package.GT_STATE_FMS)&lt;/TT_VALUE_OFF&gt;
		&lt;GET_STATE_EXTERNAL&gt;(L:XMLVAR_SpeedIsManuallySet) sp0&lt;/GET_STATE_EXTERNAL&gt;
		&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_PUSH_SPEEDMODE_TITLE&lt;/TOOLTIP_TITLE&gt;
		&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_PUSH_SPEEDMODE_ACTION_SET&lt;/TT_DESCRIPTION_ID&gt;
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
								<li>ANIM_NAME_KNOB</li>
								<li>ANIM_NAME_MODE</li>
								<li>ANIM_NAME_PUSH</li>
								<li>NODE_ID_KNOB</li>
								<li>NODE_ID_MODE</li>
								<li>PART_ID</li>
								<li>WWISE_EVENT_SPEED_KNOB</li>
								<li>WWISE_EVENT_1_SPEED_KNOB</li>
								<li>WWISE_EVENT_2_SPEED_KNOB</li>
								<li>WWISE_EVENT_1_MODE_SWITCH</li>
								<li>WWISE_EVENT_2_MODE_SWITCH</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>THRESHOLD_X_INPUT</li>
								<li>THRESHOLD_X_MOUSE</li>
							</ul>
						</div>
					</li>
				</ul>
				<div>
					<p> </p>
<p class="mb_params">Templates used:</p>
					<ul>
						<li>
							<span>ASOBO_AUTOPILOT_Knob_SpeedMach_Template</span>
							<div>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>NODE_ID (using NODE_ID_KNOB)</li>
									<li>WWISE_EVENT (using WWISE_EVENT_SPEED_KNOB)</li>
									<li>COUNT</li>
									<li>WWISE_EVENT_1 (using WWISE_EVENT_1_SPEED_KNOB)</li>
									<li>WWISE_EVENT_2 (using WWISE_EVENT_2_SPEED_KNOB)</li>
									<li>TYPE</li>
									<li>SPEED_SET_CONDITION</li>
									<li>ON_SPEED_PUSH</li>
								</ul>
							</div>
						</li>
						<li>
							<span>ASOBO_AUTOPILOT_Base_Template</span>
							<div>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>NODE_ID (using NODE_ID_MODE)</li>
									<li>INTERACTION_TYPE</li>
									<li>KNOB_TYPE</li>
									<li>NUM_STATES</li>
									<li>ANIM_NAME (using ANIM_NAME_MODE)</li>
									<li>ANIM_LAG</li>
									<li>WWISE_EVENT_1 (using WWISE_EVENT_1_MODE_SWITCH)</li>
									<li>WWISE_EVENT_2 (using WWISE_EVENT_2_MODE_SWITCH)</li>
									<li>NORMALIZED_TIME_1</li>
									<li>NORMALIZED_TIME_2</li>
									<li>IE_NAME</li>
									<li>LOCAL_VAR_TO_WATCH_0</li>
									<li>STR_STATE_ON</li>
									<li>STR_STATE_OFF</li>
									<li>SET_STATE_ON</li>
									<li>SET_STATE_OFF</li>
									<li>TT_VALUE_ON</li>
									<li>TT_VALUE_OFF</li>
									<li>GET_STATE_EXTERNAL</li>
									<li>TOOLTIP_TITLE</li>
									<li>TT_DESCRIPTION_ID</li>
								</ul>
							</div>
						</li>
					</ul>
					<p class="mb_params">Condition: Valid(SPEED_MODE_ALWAYS_ON)</p>
					<ul>
						
						<li>
							<div>
								<div class="collapsible">Case: True</div>
								<div class="collapsibleContent">
									<p> </p>
<p class="mb_params">Templates used:</p>
									<ul>
										<li>
											<span>ASOBO_GT_Update</span>
											<div>
												<p class="mb_params">Parameters set:</p>
												<ul>
													<li>FREQUENCY</li>
													<li>UPDATE_CODE</li>
												</ul>
											</div>
										</li>
									</ul>
								</div>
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
				<h4 id="wt_g3000_knob_altitude_template">WT_G3000_Knob_Altitude_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_Knob_Altitude_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;ID&gt;1&lt;/ID&gt;
	&lt;/Parameters&gt;
	&lt;UseTemplate Name=&quot;ASOBO_GT_Helper_Suffix_ID_Appender&quot;&gt;
		&lt;TEMPLATE_TO_CALL&gt;WT_G3000_Knob_Altitude_SubTemplate&lt;/TEMPLATE_TO_CALL&gt;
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
								<li>ID</li>
							</ul>
						</div>
					</li>
				</ul>
				<div>
					<p> </p>
<p class="mb_params">Templates used:</p>
					<ul>
						<li>
							<span>ASOBO_GT_Helper_Suffix_ID_Appender</span>
							<div>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>TEMPLATE_TO_CALL</li>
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
				<h4 id="wt_g3000_knob_altitude_subtemplate">WT_G3000_Knob_Altitude_SubTemplate</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_Knob_Altitude_SubTemplate&quot;&gt;
	&lt;Parameters Type=&quot;Override&quot;&gt;
		&lt;Condition Check=&quot;PUSH&quot;&gt;
			&lt;TYPE&gt;PUSH&lt;/TYPE&gt;
		&lt;/Condition&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;INPUT_EVENT_ID_SOURCE&gt;AUTOPILOT&lt;/INPUT_EVENT_ID_SOURCE&gt;
		&lt;PART_ID&gt;AUTOPILOT_Knob_Altitude&lt;/PART_ID&gt;
		&lt;Condition Check=&quot;INCREMENT&quot;&gt;
			&lt;True&gt;
				&lt;NODE_ID&gt;AUTOPILOT_Knob_Altitude_#INCREMENT##SUFFIX_ID#&lt;/NODE_ID&gt;
				&lt;ANIM_NAME&gt;AUTOPILOT_Knob_Altitude_#INCREMENT##SUFFIX_ID#&lt;/ANIM_NAME&gt;
				&lt;Condition Check=&quot;TYPE&quot; Match=&quot;PUSH&quot;&gt;
					&lt;ANIM_NAME_KNOB&gt;AUTOPILOT_Knob_Altitude_#INCREMENT##SUFFIX_ID#&lt;/ANIM_NAME_KNOB&gt;
					&lt;ANIM_NAME_PUSH&gt;AUTOPILOT_Knob_Altitude_#INCREMENT#_Push#SUFFIX_ID#&lt;/ANIM_NAME_PUSH&gt;
				&lt;/Condition&gt;
				&lt;WWISE_EVENT&gt;autopilot_altitude_#INCREMENT#_knob&lt;/WWISE_EVENT&gt;
				&lt;COUNT&gt;36&lt;/COUNT&gt;
				&lt;THRESHOLD_INPUT&gt;0.0001&lt;/THRESHOLD_INPUT&gt;
				&lt;THRESHOLD_MOUSE&gt;0.003&lt;/THRESHOLD_MOUSE&gt;
				&lt;INCREMENT_IN_KNOB_ID/&gt;
			&lt;/True&gt;
			&lt;False&gt;
				&lt;IS_DYN_INCREMENT&gt;True&lt;/IS_DYN_INCREMENT&gt;
				&lt;Condition Check=&quot;INCREMENT&quot;&gt;
					&lt;False&gt;
						&lt;INCREMENT_VAR&gt;XMLVAR_Autopilot_Altitude_Increment&lt;/INCREMENT_VAR&gt;
					&lt;/False&gt;
				&lt;/Condition&gt;
				&lt;INCREMENT&gt;(L:XMLVAR_Autopilot_Altitude_Increment)&lt;/INCREMENT&gt;
				&lt;SET_INCREMENT&gt;(&amp;gt;L:XMLVAR_Autopilot_Altitude_Increment)&lt;/SET_INCREMENT&gt;
				&lt;DYN_INCREMENT_INIT&gt;100&lt;/DYN_INCREMENT_INIT&gt;
				&lt;NODE_ID&gt;AUTOPILOT_Knob_Altitude#SUFFIX_ID#&lt;/NODE_ID&gt;
				&lt;ANIM_NAME&gt;AUTOPILOT_Knob_Altitude#SUFFIX_ID#&lt;/ANIM_NAME&gt;
				&lt;WWISE_EVENT&gt;autopilot_altitude_knob&lt;/WWISE_EVENT&gt;
				&lt;COUNT&gt;36&lt;/COUNT&gt;
				&lt;THRESHOLD_X_INPUT&gt;0.05&lt;/THRESHOLD_X_INPUT&gt;
				&lt;THRESHOLD_X_MOUSE&gt;0.01&lt;/THRESHOLD_X_MOUSE&gt;
				&lt;Switch Param=&quot;TYPE&quot;&gt;
					&lt;Case Value=&quot;PUSH&quot;&gt;
						&lt;ANIM_NAME_KNOB&gt;AUTOPILOT_Knob_Altitude#SUFFIX_ID#&lt;/ANIM_NAME_KNOB&gt;
						&lt;ANIM_NAME_PUSH&gt;AUTOPILOT_Knob_Altitude_Push#SUFFIX_ID#&lt;/ANIM_NAME_PUSH&gt;
						&lt;ALT_PUSH_TYPE&gt;ALT_SYNC&lt;/ALT_PUSH_TYPE&gt;
					&lt;/Case&gt;
				&lt;/Switch&gt;
			&lt;/False&gt;
		&lt;/Condition&gt;
		&lt;ALT_LOCK_INDEX&gt;0&lt;/ALT_LOCK_INDEX&gt;
		&lt;WWISE_EVENT_1&gt;autopilot_knob_push_button_on&lt;/WWISE_EVENT_1&gt;
		&lt;NORMALIZED_TIME_1&gt;0.1&lt;/NORMALIZED_TIME_1&gt;
		&lt;WWISE_EVENT_2&gt;autopilot_knob_push_button_off&lt;/WWISE_EVENT_2&gt;
		&lt;NORMALIZED_TIME_2&gt;0.3&lt;/NORMALIZED_TIME_2&gt;
		&lt;Switch Param=&quot;ALT_PUSH_TYPE&quot;&gt;
			&lt;Case Value=&quot;ALT_FINE_TUNE&quot;&gt;
				&lt;FINE_TUNE_INCREMENT&gt;100&lt;/FINE_TUNE_INCREMENT&gt;
			&lt;/Case&gt;
		&lt;/Switch&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;Condition Check=&quot;INCREMENT_IN_KNOB_ID&quot;&gt;
			&lt;True&gt;
				&lt;KNOB_ID&gt;Altitude_#INCREMENT#&lt;/KNOB_ID&gt;
			&lt;/True&gt;
			&lt;False&gt;
				&lt;KNOB_ID&gt;Altitude&lt;/KNOB_ID&gt;
			&lt;/False&gt;
		&lt;/Condition&gt;
		&lt;SET_STATE_EXTERNAL&gt;
				p0 0 &amp;gt; if{
					#ALT_LOCK_INDEX# #INCREMENT# (&amp;gt;K:2:AP_ALT_VAR_INC)
				} els{
					#ALT_LOCK_INDEX# #INCREMENT# (&amp;gt;K:2:AP_ALT_VAR_DEC)
				}
			&lt;/SET_STATE_EXTERNAL&gt;
		&lt;Switch Param=&quot;TYPE&quot;&gt;
			&lt;Case Value=&quot;PUSH&quot;&gt;
				&lt;ADDITIONAL_EVENT_TYPE&gt;PUSH&lt;/ADDITIONAL_EVENT_TYPE&gt;
				&lt;Switch Param=&quot;ALT_PUSH_TYPE&quot;&gt;
					&lt;Case Value=&quot;ALT_SYNC&quot;&gt;
						&lt;BTN_ID_EXTERNAL&gt;Altitude_Sync&lt;/BTN_ID_EXTERNAL&gt;
						&lt;BTN_SET_STATE_EXTERNAL&gt;(A:INDICATED ALTITUDE, feet) (&amp;gt;K:AP_ALT_VAR_SET_ENGLISH)&lt;/BTN_SET_STATE_EXTERNAL&gt;
						&lt;TT_DESCRIPTION_ID_BTN&gt;@TT_Package.AUTOPILOT_KNOB_ALTITUDESELECTED_ACTION_PUSH&lt;/TT_DESCRIPTION_ID_BTN&gt;
					&lt;/Case&gt;
					&lt;Case Value=&quot;ALT_FINE_TUNE&quot;&gt;
						&lt;BTN_ID_EXTERNAL&gt;Altitude_Fine_Tune&lt;/BTN_ID_EXTERNAL&gt;
						&lt;BTN_SET_STATE_EXTERNAL&gt;#FINE_TUNE_INCREMENT# #DYN_INCREMENT_INIT# #INCREMENT# #FINE_TUNE_INCREMENT# != ? #SET_INCREMENT#&lt;/BTN_SET_STATE_EXTERNAL&gt;
						&lt;TT_DESCRIPTION_ID_BTN&gt;@TT_Package.AUTOPILOT_KNOB_ALTITUDE_INCREMENT_ACTION&lt;/TT_DESCRIPTION_ID_BTN&gt;
						&lt;PUSH_ANIM_HANDLED_SEPARATELY&gt;True&lt;/PUSH_ANIM_HANDLED_SEPARATELY&gt;
						&lt;BTN_ANIM_CODE&gt;#INCREMENT# #FINE_TUNE_INCREMENT# == 100 *&lt;/BTN_ANIM_CODE&gt;
						&lt;BTN_LOCAL_VAR_TO_WATCH_0&gt;#INCREMENT_VAR#&lt;/BTN_LOCAL_VAR_TO_WATCH_0&gt;
						&lt;BTN_VALUE_CODE&gt;#INCREMENT# #FINE_TUNE_INCREMENT# ==&lt;/BTN_VALUE_CODE&gt;
						&lt;BTN_TT_VALUE_ON&gt;&amp;apos;100&amp;apos;&lt;/BTN_TT_VALUE_ON&gt;
						&lt;BTN_TT_VALUE_OFF&gt;&amp;apos;1000&amp;apos;&lt;/BTN_TT_VALUE_OFF&gt;
					&lt;/Case&gt;
				&lt;/Switch&gt;
			&lt;/Case&gt;
		&lt;/Switch&gt;
	&lt;/Parameters&gt;
	&lt;Component ID=&quot;#NODE_ID#&quot; Node=&quot;#NODE_ID#&quot;&gt;
		&lt;Condition Valid=&quot;IS_DYN_INCREMENT&quot;&gt;
			&lt;UseTemplate Name=&quot;ASOBO_GT_Update&quot;&gt;
				&lt;UPDATE_ONCE&gt;True&lt;/UPDATE_ONCE&gt;
				&lt;UPDATE_CODE&gt;#DYN_INCREMENT_INIT# #SET_INCREMENT#&lt;/UPDATE_CODE&gt;
			&lt;/UseTemplate&gt;
		&lt;/Condition&gt;
		&lt;Switch Param=&quot;ADDITIONAL_EVENT_TYPE&quot;&gt;
			&lt;Case Value=&quot;PUSH_PULL&quot;&gt;
				&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Push_Event_Only_Template&quot;&gt;
					&lt;BTN_ID&gt;#BTN_ID_PULL#&lt;/BTN_ID&gt;
					&lt;EVENT_TYPE&gt;PULL&lt;/EVENT_TYPE&gt;
					&lt;SET_STATE_EXTERNAL&gt;#PULL_SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
					&lt;TT_DESCRIPTION_ID&gt;#TT_DESCRIPTION_ID_PULL#&lt;/TT_DESCRIPTION_ID&gt;
					&lt;Condition Valid=&quot;TT_DESCRIPTION_ID_PULL_IS_DYNAMIC&quot;&gt;
						&lt;TT_DESCRIPTION_IS_DYNAMIC&gt;#TT_DESCRIPTION_ID_PULL_IS_DYNAMIC#&lt;/TT_DESCRIPTION_IS_DYNAMIC&gt;
					&lt;/Condition&gt;
				&lt;/UseTemplate&gt;
				&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Push_Event_Only_Template&quot;&gt;
					&lt;BTN_ID&gt;#BTN_ID_PUSH#&lt;/BTN_ID&gt;
					&lt;EVENT_TYPE&gt;PUSH&lt;/EVENT_TYPE&gt;
					&lt;SET_STATE_EXTERNAL&gt;#PUSH_SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
					&lt;TT_DESCRIPTION_ID&gt;#TT_DESCRIPTION_ID_PUSH#&lt;/TT_DESCRIPTION_ID&gt;
					&lt;Condition Valid=&quot;TT_DESCRIPTION_ID_PUSH_IS_DYNAMIC&quot;&gt;
						&lt;TT_DESCRIPTION_IS_DYNAMIC&gt;#TT_DESCRIPTION_ID_PUSH_IS_DYNAMIC#&lt;/TT_DESCRIPTION_IS_DYNAMIC&gt;
					&lt;/Condition&gt;
				&lt;/UseTemplate&gt;
			&lt;/Case&gt;
			&lt;Case Value=&quot;PUSH&quot;&gt;
				&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Push_Event_Only_Template&quot;&gt;
					&lt;BTN_ID&gt;#BTN_ID_EXTERNAL#&lt;/BTN_ID&gt;
					&lt;EVENT_TYPE&gt;PUSH&lt;/EVENT_TYPE&gt;
					&lt;SET_STATE_EXTERNAL&gt;#BTN_SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
					&lt;TT_DESCRIPTION_ID&gt;#TT_DESCRIPTION_ID_BTN#&lt;/TT_DESCRIPTION_ID&gt;
					&lt;Condition NotEmpty=&quot;BTN_VALUE_CODE&quot;&gt;
						&lt;VALUE_CODE&gt;#BTN_VALUE_CODE#&lt;/VALUE_CODE&gt;
						&lt;TT_VALUE&gt;#BTN_VALUE_CODE# if{ #BTN_TT_VALUE_ON# } els{ #BTN_TT_VALUE_OFF# }&lt;/TT_VALUE&gt;
						&lt;TT_VALUE_IS_DYNAMIC&gt;True&lt;/TT_VALUE_IS_DYNAMIC&gt;
					&lt;/Condition&gt;
					&lt;Condition NotEmpty=&quot;BTN_LOCAL_VAR_TO_WATCH_0&quot;&gt;
						&lt;LOCAL_VAR_TO_WATCH_0&gt;#BTN_LOCAL_VAR_TO_WATCH_0#&lt;/LOCAL_VAR_TO_WATCH_0&gt;
					&lt;/Condition&gt;
				&lt;/UseTemplate&gt;
				&lt;Condition NotEmpty=&quot;PUSH_ANIM_HANDLED_SEPARATELY&quot;&gt;
					&lt;UseTemplate Name=&quot;ASOBO_GT_Anim_Code&quot;&gt;
						&lt;ANIM_CODE&gt;#BTN_ANIM_CODE#&lt;/ANIM_CODE&gt;
						&lt;ANIM_NAME&gt;#ANIM_NAME_PUSH#&lt;/ANIM_NAME&gt;
						&lt;ANIM_LAG&gt;100&lt;/ANIM_LAG&gt;
					&lt;/UseTemplate&gt;
				&lt;/Condition&gt;
			&lt;/Case&gt;
		&lt;/Switch&gt;
		&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Knob_Template&quot;&gt;
			&lt;BINDING_INC_0&gt;Inc_Event&lt;/BINDING_INC_0&gt;
			&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
			&lt;BINDING_INC_0_EVENT_ID&gt;AP_ALT_VAR_INC&lt;/BINDING_INC_0_EVENT_ID&gt;
			&lt;BINDING_INC_0_EVENT_ID_ONLY&gt;True&lt;/BINDING_INC_0_EVENT_ID_ONLY&gt;
			&lt;BINDING_DEC_0&gt;Dec_Event&lt;/BINDING_DEC_0&gt;
			&lt;BINDING_DEC_0_PARAM_0&gt;1&lt;/BINDING_DEC_0_PARAM_0&gt;
			&lt;BINDING_DEC_0_EVENT_ID&gt;AP_ALT_VAR_DEC&lt;/BINDING_DEC_0_EVENT_ID&gt;
			&lt;BINDING_DEC_0_EVENT_ID_ONLY&gt;True&lt;/BINDING_DEC_0_EVENT_ID_ONLY&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_KNOB_ALTITUDESELECTED_ACTION_ADJUST&lt;/TT_DESCRIPTION_ID&gt;
			&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_KNOB_ALTITUDESELECTED_TITLE&lt;/TOOLTIP_TITLE&gt;
			&lt;GET_TT_VALUE_STATE&gt;(A:AUTOPILOT ALTITUDE LOCK VAR:#ALT_LOCK_INDEX#, feet) sp0&lt;/GET_TT_VALUE_STATE&gt;
			&lt;FORMAT_VALUE&gt;l0 &amp;apos;%d ft&amp;apos; @sprintf&lt;/FORMAT_VALUE&gt;
			&lt;Switch Param=&quot;ADDITIONAL_EVENT_TYPE&quot;&gt;
				&lt;Case Value=&quot;PUSH_PULL&quot;&gt;
					&lt;TEMPLATE_VARIANT&gt;_PushPull&lt;/TEMPLATE_VARIANT&gt;
					&lt;PULL_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_PULL#_#DEFAULT_BINDING_STR#)&lt;/PULL_CODE&gt;
					&lt;PUSH_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_PUSH#_#DEFAULT_BINDING_STR#)&lt;/PUSH_CODE&gt;
					&lt;TOOLTIP_ENTRY_1&gt;#INPUT_EVENT_ID_SOURCE#_#BTN_ID_PULL#&lt;/TOOLTIP_ENTRY_1&gt;
					&lt;TOOLTIP_ENTRY_2&gt;#INPUT_EVENT_ID_SOURCE#_#BTN_ID_PUSH#&lt;/TOOLTIP_ENTRY_2&gt;
				&lt;/Case&gt;
			&lt;/Switch&gt;
		&lt;/UseTemplate&gt;
		&lt;Condition Check=&quot;EMISSIVE_KNOB&quot;&gt;
			&lt;UseTemplate Name=&quot;ASOBO_GT_Emissive_Gauge&quot;/&gt;
		&lt;/Condition&gt;
	&lt;/Component&gt;
&lt;/Template&gt;
</div>
				<p class="mb_params">Parameters initialization:</p>
				<ul>
					<li>
						<span class="templateParametersOverride">Override</span>
						<div>
							<p class="mb_params">Condition: Check(PUSH)</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: True</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>TYPE</li>
											</ul>
										</div>
									</div>
								</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>INPUT_EVENT_ID_SOURCE</li>
								<li>PART_ID</li>
								<li>ALT_LOCK_INDEX</li>
								<li>WWISE_EVENT_1</li>
								<li>NORMALIZED_TIME_1</li>
								<li>WWISE_EVENT_2</li>
								<li>NORMALIZED_TIME_2</li>
							</ul>
							<p class="mb_params">Condition: Check(INCREMENT)</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: True</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>NODE_ID (using INCREMENT, SUFFIX_ID)</li>
												<li>ANIM_NAME (using INCREMENT, SUFFIX_ID)</li>
												<li>WWISE_EVENT (using INCREMENT)</li>
												<li>COUNT</li>
												<li>THRESHOLD_INPUT</li>
												<li>THRESHOLD_MOUSE</li>
												<li>INCREMENT_IN_KNOB_ID</li>
											</ul>
											<p class="mb_params">Condition: Check(TYPE)</p>
											<ul>
												
												<li>
													<div>
														<div class="collapsible">Case: True</div>
														<div class="collapsibleContent">
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>ANIM_NAME_KNOB (using INCREMENT, SUFFIX_ID)</li>
																<li>ANIM_NAME_PUSH (using INCREMENT, SUFFIX_ID)</li>
															</ul>
														</div>
													</div>
												</li>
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
												<li>IS_DYN_INCREMENT</li>
												<li>INCREMENT</li>
												<li>SET_INCREMENT</li>
												<li>DYN_INCREMENT_INIT</li>
												<li>NODE_ID (using SUFFIX_ID)</li>
												<li>ANIM_NAME (using SUFFIX_ID)</li>
												<li>WWISE_EVENT</li>
												<li>COUNT</li>
												<li>THRESHOLD_X_INPUT</li>
												<li>THRESHOLD_X_MOUSE</li>
											</ul>
											<p class="mb_params">Condition: Check(INCREMENT)</p>
											<ul>
												
												<li>
													<div>
														<div class="collapsible">Case: False</div>
														<div class="collapsibleContent">
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>INCREMENT_VAR</li>
															</ul>
														</div>
													</div>
												</li>
											</ul>
											<p class="mb_params">Condition: Switch(TYPE)</p>
											<ul>
												
												<li>
													<div>
														<div class="collapsible">Case: PUSH</div>
														<div class="collapsibleContent">
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>ANIM_NAME_KNOB (using SUFFIX_ID)</li>
																<li>ANIM_NAME_PUSH (using SUFFIX_ID)</li>
																<li>ALT_PUSH_TYPE</li>
															</ul>
														</div>
													</div>
												</li>
											</ul>
										</div>
									</div>
								</li>
							</ul>
							<p class="mb_params">Condition: Switch(ALT_PUSH_TYPE)</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: ALT_FINE_TUNE</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>FINE_TUNE_INCREMENT</li>
											</ul>
										</div>
									</div>
								</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>SET_STATE_EXTERNAL (using ALT_LOCK_INDEX, INCREMENT)</li>
							</ul>
							<p class="mb_params">Condition: Check(INCREMENT_IN_KNOB_ID)</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: True</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>KNOB_ID (using INCREMENT)</li>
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
												<li>KNOB_ID</li>
											</ul>
										</div>
									</div>
								</li>
							</ul>
							<p class="mb_params">Condition: Switch(TYPE)</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: PUSH</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>ADDITIONAL_EVENT_TYPE</li>
											</ul>
											<p class="mb_params">Condition: Switch(ALT_PUSH_TYPE)</p>
											<ul>
												
												<li>
													<div>
														<div class="collapsible">Case: ALT_SYNC</div>
														<div class="collapsibleContent">
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>BTN_ID_EXTERNAL</li>
																<li>BTN_SET_STATE_EXTERNAL</li>
																<li>TT_DESCRIPTION_ID_BTN</li>
															</ul>
														</div>
													</div>
												</li>
												<li>
													<div>
														<div class="collapsible">Case: ALT_FINE_TUNE</div>
														<div class="collapsibleContent">
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>BTN_ID_EXTERNAL</li>
																<li>BTN_SET_STATE_EXTERNAL (using FINE_TUNE_INCREMENT, DYN_INCREMENT_INIT, INCREMENT, SET_INCREMENT)</li>
																<li>TT_DESCRIPTION_ID_BTN</li>
																<li>PUSH_ANIM_HANDLED_SEPARATELY</li>
																<li>BTN_ANIM_CODE (using INCREMENT, FINE_TUNE_INCREMENT)</li>
																<li>BTN_LOCAL_VAR_TO_WATCH_0 (using INCREMENT_VAR)</li>
																<li>BTN_VALUE_CODE (using INCREMENT, FINE_TUNE_INCREMENT)</li>
																<li>BTN_TT_VALUE_ON</li>
																<li>BTN_TT_VALUE_OFF</li>
															</ul>
														</div>
													</div>
												</li>
											</ul>
										</div>
									</div>
								</li>
							</ul>
						</div>
					</li>
				</ul>
				<div>
					<p class="mb_params">Parameters read:</p>
					<ul>
						<li>NODE_ID</li>
					</ul>
					<p class="mb_params">Components:</p>
					<ul>
						<li>
							<span>#NODE_ID# (Node: #NODE_ID#)</span>
							<div>
								<p> </p>
<p class="mb_params">Templates used:</p>
								<ul>
									<li>
										<span>ASOBO_AUTOPILOT_Knob_Template</span>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>BINDING_INC_0</li>
												<li>BINDING_INC_0_PARAM_0</li>
												<li>BINDING_INC_0_EVENT_ID</li>
												<li>BINDING_INC_0_EVENT_ID_ONLY</li>
												<li>BINDING_DEC_0</li>
												<li>BINDING_DEC_0_PARAM_0</li>
												<li>BINDING_DEC_0_EVENT_ID</li>
												<li>BINDING_DEC_0_EVENT_ID_ONLY</li>
												<li>TT_DESCRIPTION_ID</li>
												<li>TOOLTIP_TITLE</li>
												<li>GET_TT_VALUE_STATE (using ALT_LOCK_INDEX)</li>
												<li>FORMAT_VALUE</li>
											</ul>
											<p class="mb_params">Condition: Switch(ADDITIONAL_EVENT_TYPE)</p>
											<ul>
												
												<li>
													<div>
														<div class="collapsible">Case: PUSH_PULL</div>
														<div class="collapsibleContent">
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>TEMPLATE_VARIANT</li>
																<li>PULL_CODE (using INPUT_EVENT_ID_SOURCE, BTN_ID_PULL, DEFAULT_BINDING_STR)</li>
																<li>PUSH_CODE (using INPUT_EVENT_ID_SOURCE, BTN_ID_PUSH, DEFAULT_BINDING_STR)</li>
																<li>TOOLTIP_ENTRY_1 (using INPUT_EVENT_ID_SOURCE, BTN_ID_PULL)</li>
																<li>TOOLTIP_ENTRY_2 (using INPUT_EVENT_ID_SOURCE, BTN_ID_PUSH)</li>
															</ul>
														</div>
													</div>
												</li>
											</ul>
										</div>
									</li>
								</ul>
								<p class="mb_params">Condition: Valid(IS_DYN_INCREMENT)</p>
								<ul>
									
									<li>
										<div>
											<div class="collapsible">Case: True</div>
											<div class="collapsibleContent">
												<p> </p>
<p class="mb_params">Templates used:</p>
												<ul>
													<li>
														<span>ASOBO_GT_Update</span>
														<div>
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>UPDATE_ONCE</li>
																<li>UPDATE_CODE (using DYN_INCREMENT_INIT, SET_INCREMENT)</li>
															</ul>
														</div>
													</li>
												</ul>
											</div>
										</div>
									</li>
								</ul>
								<p class="mb_params">Condition: Switch(ADDITIONAL_EVENT_TYPE)</p>
								<ul>
									
									<li>
										<div>
											<div class="collapsible">Case: PUSH_PULL</div>
											<div class="collapsibleContent">
												<p> </p>
<p class="mb_params">Templates used:</p>
												<ul>
													<li>
														<span>ASOBO_AUTOPILOT_Push_Event_Only_Template</span>
														<div>
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>BTN_ID (using BTN_ID_PULL)</li>
																<li>EVENT_TYPE</li>
																<li>SET_STATE_EXTERNAL (using PULL_SET_STATE_EXTERNAL)</li>
																<li>TT_DESCRIPTION_ID (using TT_DESCRIPTION_ID_PULL)</li>
															</ul>
															<p class="mb_params">Condition: Valid(TT_DESCRIPTION_ID_PULL_IS_DYNAMIC)</p>
															<ul>
																
																<li>
																	<div>
																		<div class="collapsible">Case: True</div>
																		<div class="collapsibleContent">
																			<p class="mb_params">Parameters set:</p>
																			<ul>
																				<li>TT_DESCRIPTION_IS_DYNAMIC (using TT_DESCRIPTION_ID_PULL_IS_DYNAMIC)</li>
																			</ul>
																		</div>
																	</div>
																</li>
															</ul>
														</div>
													</li>
													<li>
														<span>ASOBO_AUTOPILOT_Push_Event_Only_Template</span>
														<div>
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>BTN_ID (using BTN_ID_PUSH)</li>
																<li>EVENT_TYPE</li>
																<li>SET_STATE_EXTERNAL (using PUSH_SET_STATE_EXTERNAL)</li>
																<li>TT_DESCRIPTION_ID (using TT_DESCRIPTION_ID_PUSH)</li>
															</ul>
															<p class="mb_params">Condition: Valid(TT_DESCRIPTION_ID_PUSH_IS_DYNAMIC)</p>
															<ul>
																
																<li>
																	<div>
																		<div class="collapsible">Case: True</div>
																		<div class="collapsibleContent">
																			<p class="mb_params">Parameters set:</p>
																			<ul>
																				<li>TT_DESCRIPTION_IS_DYNAMIC (using TT_DESCRIPTION_ID_PUSH_IS_DYNAMIC)</li>
																			</ul>
																		</div>
																	</div>
																</li>
															</ul>
														</div>
													</li>
												</ul>
											</div>
										</div>
									</li>
									<li>
										<div>
											<div class="collapsible">Case: PUSH</div>
											<div class="collapsibleContent">
												<p> </p>
<p class="mb_params">Templates used:</p>
												<ul>
													<li>
														<span>ASOBO_AUTOPILOT_Push_Event_Only_Template</span>
														<div>
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>BTN_ID (using BTN_ID_EXTERNAL)</li>
																<li>EVENT_TYPE</li>
																<li>SET_STATE_EXTERNAL (using BTN_SET_STATE_EXTERNAL)</li>
																<li>TT_DESCRIPTION_ID (using TT_DESCRIPTION_ID_BTN)</li>
															</ul>
															<p class="mb_params">Condition: NotEmpty(BTN_VALUE_CODE)</p>
															<ul>
																
																<li>
																	<div>
																		<div class="collapsible">Case: True</div>
																		<div class="collapsibleContent">
																			<p class="mb_params">Parameters set:</p>
																			<ul>
																				<li>VALUE_CODE (using BTN_VALUE_CODE)</li>
																				<li>TT_VALUE (using BTN_VALUE_CODE, BTN_TT_VALUE_ON, BTN_TT_VALUE_OFF)</li>
																				<li>TT_VALUE_IS_DYNAMIC</li>
																			</ul>
																		</div>
																	</div>
																</li>
															</ul>
															<p class="mb_params">Condition: NotEmpty(BTN_LOCAL_VAR_TO_WATCH_0)</p>
															<ul>
																
																<li>
																	<div>
																		<div class="collapsible">Case: True</div>
																		<div class="collapsibleContent">
																			<p class="mb_params">Parameters set:</p>
																			<ul>
																				<li>LOCAL_VAR_TO_WATCH_0 (using BTN_LOCAL_VAR_TO_WATCH_0)</li>
																			</ul>
																		</div>
																	</div>
																</li>
															</ul>
														</div>
													</li>
												</ul>
												<p class="mb_params">Condition: NotEmpty(PUSH_ANIM_HANDLED_SEPARATELY)</p>
												<ul>
													
													<li>
														<div>
															<div class="collapsible">Case: True</div>
															<div class="collapsibleContent">
																<p> </p>
<p class="mb_params">Templates used:</p>
																<ul>
																	<li>
																		<span>ASOBO_GT_Anim_Code</span>
																		<div>
																			<p class="mb_params">Parameters set:</p>
																			<ul>
																				<li>ANIM_CODE (using BTN_ANIM_CODE)</li>
																				<li>ANIM_NAME (using ANIM_NAME_PUSH)</li>
																				<li>ANIM_LAG</li>
																			</ul>
																		</div>
																	</li>
																</ul>
															</div>
														</div>
													</li>
												</ul>
											</div>
										</div>
									</li>
								</ul>
								<p class="mb_params">Condition: Check(EMISSIVE_KNOB)</p>
								<ul>
									
									<li>
										<div>
											<div class="collapsible">Case: True</div>
											<div class="collapsibleContent">
												<p> </p>
<p class="mb_params">Templates used:</p>
												<ul>
													<li>
														<span>ASOBO_GT_Emissive_Gauge</span>
													</li>
												</ul>
											</div>
										</div>
									</li>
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
				<h4 id="wt_g3000_push_autopilot_nav_template">WT_G3000_Push_Autopilot_Nav_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_Push_Autopilot_Nav_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;DEFAULT_NAME&gt;Navigation&lt;/DEFAULT_NAME&gt;
		&lt;GET_STATE_EXTERNAL&gt;(L:WTAP_Garmin_Nav_Mode_On, Bool) sp0&lt;/GET_STATE_EXTERNAL&gt;
		&lt;EMISSIVE_CODE_ACTIVE&gt;(L:WTAP_Garmin_Nav_Mode_On, Bool)&lt;/EMISSIVE_CODE_ACTIVE&gt;
		&lt;LOCAL_VAR_TO_WATCH_0&gt;WTAP_Garmin_Nav_Mode_On&lt;/LOCAL_VAR_TO_WATCH_0&gt;
	&lt;/Parameters&gt;
	&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Push_Template&quot;&gt;
		&lt;SIM_STATE_IS_ON_EXTERNAL&gt;l0&lt;/SIM_STATE_IS_ON_EXTERNAL&gt;
		&lt;SET_STATE_EXTERNAL&gt;(&amp;gt;K:AP_NAV1_HOLD)&lt;/SET_STATE_EXTERNAL&gt;
		&lt;BTN_ID&gt;NAV_Mode&lt;/BTN_ID&gt;
		&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_PUSH_NAVIGATION_ACTION_SET&lt;/TT_DESCRIPTION_ID&gt;
		&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_PUSH_NAVIGATION_TITLE&lt;/TOOLTIP_TITLE&gt;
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
								<li>DEFAULT_NAME</li>
								<li>GET_STATE_EXTERNAL</li>
								<li>EMISSIVE_CODE_ACTIVE</li>
								<li>LOCAL_VAR_TO_WATCH_0</li>
							</ul>
						</div>
					</li>
				</ul>
				<div>
					<p> </p>
<p class="mb_params">Templates used:</p>
					<ul>
						<li>
							<span>ASOBO_AUTOPILOT_Push_Template</span>
							<div>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>SIM_STATE_IS_ON_EXTERNAL</li>
									<li>SET_STATE_EXTERNAL</li>
									<li>BTN_ID</li>
									<li>TT_DESCRIPTION_ID</li>
									<li>TOOLTIP_TITLE</li>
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
				<h4 id="wt_g3000_push_autopilot_approach_template">WT_G3000_Push_Autopilot_Approach_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_Push_Autopilot_Approach_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;DEFAULT_NAME&gt;Approach&lt;/DEFAULT_NAME&gt;
		&lt;GET_STATE_EXTERNAL&gt;(L:WTAP_Garmin_Approach_Mode_On, Bool) sp0&lt;/GET_STATE_EXTERNAL&gt;
		&lt;EMISSIVE_CODE_ACTIVE&gt;(L:WTAP_Garmin_Approach_Mode_On, Bool)&lt;/EMISSIVE_CODE_ACTIVE&gt;
		&lt;LOCAL_VAR_TO_WATCH_0&gt;WTAP_Garmin_Approach_Mode_On&lt;/LOCAL_VAR_TO_WATCH_0&gt;
	&lt;/Parameters&gt;
	&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Push_Template&quot;&gt;
		&lt;SIM_STATE_IS_ON_EXTERNAL&gt;l0&lt;/SIM_STATE_IS_ON_EXTERNAL&gt;
		&lt;SET_STATE_EXTERNAL&gt;(&amp;gt;K:AP_APR_HOLD)&lt;/SET_STATE_EXTERNAL&gt;
		&lt;BTN_ID&gt;Approach_Button&lt;/BTN_ID&gt;
		&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_PUSH_APPROACH_ACTION&lt;/TT_DESCRIPTION_ID&gt;
		&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_PUSH_APPROACH_TITLE&lt;/TOOLTIP_TITLE&gt;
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
								<li>DEFAULT_NAME</li>
								<li>GET_STATE_EXTERNAL</li>
								<li>EMISSIVE_CODE_ACTIVE</li>
								<li>LOCAL_VAR_TO_WATCH_0</li>
							</ul>
						</div>
					</li>
				</ul>
				<div>
					<p> </p>
<p class="mb_params">Templates used:</p>
					<ul>
						<li>
							<span>ASOBO_AUTOPILOT_Push_Template</span>
							<div>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>SIM_STATE_IS_ON_EXTERNAL</li>
									<li>SET_STATE_EXTERNAL</li>
									<li>BTN_ID</li>
									<li>TT_DESCRIPTION_ID</li>
									<li>TOOLTIP_TITLE</li>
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
				<h4 id="wt_g3000_button_toga_template">WT_G3000_Button_Toga_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_Button_Toga_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;ID&gt;1&lt;/ID&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;BTN_ID&gt;TOGA_#ID#&lt;/BTN_ID&gt;
		&lt;NODE_ID&gt;ENGINE_Push_TOGA_#ID#&lt;/NODE_ID&gt;
		&lt;ANIM_NAME&gt;ENGINE_Push_TOGA_#ID#&lt;/ANIM_NAME&gt;
		&lt;PART_ID&gt;ENGINE_Push_TOGA&lt;/PART_ID&gt;
		&lt;VAR_NAME&gt;WT_TOGA_ACTIVE&lt;/VAR_NAME&gt;
		&lt;WWISE_EVENT_1&gt;engine_toga_switch_on&lt;/WWISE_EVENT_1&gt;
		&lt;NORMALIZED_TIME_1&gt;0.1&lt;/NORMALIZED_TIME_1&gt;
		&lt;WWISE_EVENT_2&gt;engine_toga_switch_off&lt;/WWISE_EVENT_2&gt;
		&lt;NORMALIZED_TIME_2&gt;0.5&lt;/NORMALIZED_TIME_2&gt;
		&lt;TOOLTIP_TITLE&gt;@TT_Package.ENGINE_PUSH_TOGA_TITLE&lt;/TOOLTIP_TITLE&gt;
		&lt;TT_DESCRIPTION_ID&gt;@TT_Package.ENGINE_PUSH_TOGA_ACTION&lt;/TT_DESCRIPTION_ID&gt;
	&lt;/Parameters&gt;
	&lt;Component ID=&quot;#NODE_ID#&quot; Node=&quot;#NODE_ID#&quot;&gt;
		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;TOOLTIP_ENTRY_0&gt;ENGINE_#BTN_ID#&lt;/TOOLTIP_ENTRY_0&gt;
		&lt;/Parameters&gt;
		&lt;UseInputEvent ID=&quot;ENGINE&quot;&gt;
			&lt;SET_STATE_EXTERNAL&gt;(&amp;gt;K:AUTO_THROTTLE_TO_GA) (L:#VAR_NAME#, Bool) (&amp;gt;O:ENGINE_#BTN_ID#_Position)&lt;/SET_STATE_EXTERNAL&gt;
			&lt;GET_STATE_EXTERNAL&gt;(L:#VAR_NAME#, Bool) sp0&lt;/GET_STATE_EXTERNAL&gt;
			&lt;SIM_STATE_IS_ON_EXTERNAL&gt;l0&lt;/SIM_STATE_IS_ON_EXTERNAL&gt;
			&lt;LOCAL_VAR_TO_WATCH_0&gt;#VAR_NAME#&lt;/LOCAL_VAR_TO_WATCH_0&gt;
		&lt;/UseInputEvent&gt;
		&lt;UseTemplate Name=&quot;ASOBO_GT_Push_Button&quot;&gt;
			&lt;LEFT_SINGLE_CODE&gt;(&amp;gt;B:ENGINE_#BTN_ID#_Toggle)&lt;/LEFT_SINGLE_CODE&gt;
		&lt;/UseTemplate&gt;
	&lt;/Component&gt;
&lt;/Template&gt;
</div>
				<p class="mb_params">Parameters initialization:</p>
				<ul>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>ID</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>BTN_ID (using ID)</li>
								<li>NODE_ID (using ID)</li>
								<li>ANIM_NAME (using ID)</li>
								<li>PART_ID</li>
								<li>VAR_NAME</li>
								<li>WWISE_EVENT_1</li>
								<li>NORMALIZED_TIME_1</li>
								<li>WWISE_EVENT_2</li>
								<li>NORMALIZED_TIME_2</li>
								<li>TOOLTIP_TITLE</li>
								<li>TT_DESCRIPTION_ID</li>
							</ul>
						</div>
					</li>
				</ul>
				<div>
					<p class="mb_params">Parameters read:</p>
					<ul>
						<li>NODE_ID</li>
					</ul>
					<p class="mb_params">Components:</p>
					<ul>
						<li>
							<span>#NODE_ID# (Node: #NODE_ID#)</span>
							<div>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>TOOLTIP_ENTRY_0 (using BTN_ID)</li>
									<li>SET_STATE_EXTERNAL (using VAR_NAME, BTN_ID)</li>
									<li>GET_STATE_EXTERNAL (using VAR_NAME)</li>
									<li>SIM_STATE_IS_ON_EXTERNAL</li>
									<li>LOCAL_VAR_TO_WATCH_0 (using VAR_NAME)</li>
								</ul>
								<p> </p>
<p class="mb_params">Templates used:</p>
								<ul>
									<li>
										<span>ASOBO_GT_Push_Button</span>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>LEFT_SINGLE_CODE (using BTN_ID)</li>
											</ul>
										</div>
									</li>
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
  <p> </p>

