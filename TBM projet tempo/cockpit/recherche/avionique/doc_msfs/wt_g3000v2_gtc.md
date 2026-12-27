# GTC<no value>
<a href="..\..\..\..\..\template-explorer\" class="link_back_header">[Go back to index]</a>
		<h2 id="top">WorkingTitle\GlassCockpit\G3000v2\BehaviorsV1\GTC.xml</h2>
		<div class="collapsible">Source XML</div>
		<div class="xmlSource collapsibleContent">&lt;ModelBehaviors&gt;
	&lt;Include ModelBehaviorFile=&quot;Asobo\Generic.xml&quot;/&gt;
	&lt;Include ModelBehaviorFile=&quot;Asobo\GlassCockpit\AS3000.xml&quot;/&gt;
	&lt;Include ModelBehaviorFile=&quot;Asobo\GlassCockpit\Inputs\AS1000_Inputs.xml&quot;/&gt;
	&lt;Include RelativeFile=&quot;Common.xml&quot;/&gt;

	&lt;ParametersFn Name=&quot;G3000_GTC_Backlight_Var&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;RETURN_TYPE_PARAM_NAME&gt;BACKLIGHT_VAR_TYPE&lt;/RETURN_TYPE_PARAM_NAME&gt;
			&lt;RETURN_NAME_PARAM_NAME&gt;BACKLIGHT_VAR_NAME&lt;/RETURN_NAME_PARAM_NAME&gt;
			&lt;ID&gt;1&lt;/ID&gt;
		&lt;/Parameters&gt;
		&lt;ReturnParameters&gt;
			&lt;#RETURN_TYPE_PARAM_NAME#&gt;L:1&lt;/#RETURN_TYPE_PARAM_NAME#&gt;
			&lt;#RETURN_NAME_PARAM_NAME#&gt;WTG3000_Gtc_Backlight_#ID#&lt;/#RETURN_NAME_PARAM_NAME#&gt;
		&lt;/ReturnParameters&gt;
	&lt;/ParametersFn&gt;

	&lt;Template Name=&quot;WT_G3000_GTC_Template&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;ID&gt;1&lt;/ID&gt;
		&lt;/Parameters&gt;

		&lt;UseTemplate Name=&quot;ASOBO_GT_Helper_Suffix_ID_Appender&quot;&gt;
			&lt;Switch Param=&quot;ORIENTATION&quot;&gt;
				&lt;Case Value=&quot;Horizontal&quot;&gt;
					&lt;TEMPLATE_TO_CALL&gt;WT_G3000_GTC_Horizontal_SubTemplate&lt;/TEMPLATE_TO_CALL&gt;
				&lt;/Case&gt;
				&lt;Default&gt;
					&lt;TEMPLATE_TO_CALL&gt;WT_G3000_GTC_Vertical_SubTemplate&lt;/TEMPLATE_TO_CALL&gt;
				&lt;/Default&gt;
			&lt;/Switch&gt;
		&lt;/UseTemplate&gt;
	&lt;/Template&gt;

	&lt;!-- Vertical GTC (570/575) --&gt;

	&lt;Template Name=&quot;WT_G3000_GTC_Vertical_SubTemplate&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;AS3000&gt;AS580&lt;/AS3000&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;SCREEN_NODE_ID&gt;#AS3000#_Screen#SUFFIX_ID#&lt;/SCREEN_NODE_ID&gt;
			&lt;INPUT_EVENT_ID_SOURCE&gt;AS3000_TSC_Vertical#SUFFIX_ID#&lt;/INPUT_EVENT_ID_SOURCE&gt;
			&lt;KEY_PREFIX&gt;AS3000_TSC_Vertical_#ID#&lt;/KEY_PREFIX&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;UseParametersFn Name=&quot;G3000_GTC_Backlight_Var&quot;&gt;
			&lt;/UseParametersFn&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;EMISSIVE_MIN&gt;0.02&lt;/EMISSIVE_MIN&gt;
			&lt;EMISSIVE_MAX&gt;1&lt;/EMISSIVE_MAX&gt;
			&lt;EMISSIVE_GAMMA&gt;2.2&lt;/EMISSIVE_GAMMA&gt;
			&lt;EMISSIVE_INPUT&gt;(#BACKLIGHT_VAR_TYPE#:#BACKLIGHT_VAR_NAME#)&lt;/EMISSIVE_INPUT&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;SCREEN_EMISSIVE_MIN&gt;#EMISSIVE_MIN#&lt;/SCREEN_EMISSIVE_MIN&gt;
			&lt;SCREEN_EMISSIVE_MAX&gt;#EMISSIVE_MAX#&lt;/SCREEN_EMISSIVE_MAX&gt;
			&lt;SCREEN_EMISSIVE_GAMMA&gt;#EMISSIVE_GAMMA#&lt;/SCREEN_EMISSIVE_GAMMA&gt;
			&lt;SCREEN_EMISSIVE_INPUT&gt;#EMISSIVE_INPUT#&lt;/SCREEN_EMISSIVE_INPUT&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;KNOB_EMISSIVE_MIN&gt;#EMISSIVE_MIN#&lt;/KNOB_EMISSIVE_MIN&gt;
			&lt;KNOB_EMISSIVE_MAX&gt;#EMISSIVE_MAX#&lt;/KNOB_EMISSIVE_MAX&gt;
			&lt;KNOB_EMISSIVE_GAMMA&gt;#EMISSIVE_GAMMA#&lt;/KNOB_EMISSIVE_GAMMA&gt;
			&lt;KNOB_EMISSIVE_INPUT&gt;#EMISSIVE_INPUT#&lt;/KNOB_EMISSIVE_INPUT&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;UseParametersFn Name=&quot;G3000_Emissive_Power_Curve&quot;&gt;
				&lt;PREFIX&gt;SCREEN&lt;/PREFIX&gt;
			&lt;/UseParametersFn&gt;
			&lt;UseParametersFn Name=&quot;G3000_Emissive_Power_Curve&quot;&gt;
				&lt;PREFIX&gt;KNOB&lt;/PREFIX&gt;
			&lt;/UseParametersFn&gt;
		&lt;/Parameters&gt;

		&lt;UseTemplate Name=&quot;ASOBO_AS3000_TSC_Screen_Template&quot;&gt;
			&lt;NODE_ID&gt;#SCREEN_NODE_ID#&lt;/NODE_ID&gt;
			&lt;AS3000&gt;AS3000&lt;/AS3000&gt;
			&lt;EMISSIVE_CODE&gt;#SCREEN_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
		&lt;/UseTemplate&gt;

		&lt;Component ID=&quot;AS580_Knobs_#ID#&quot;&gt;
			&lt;Parameters Type=&quot;Default&quot;&gt;
				&lt;WWISE_EVENT_LARGE_KNOB&gt;AS580_big_knob_turn&lt;/WWISE_EVENT_LARGE_KNOB&gt;
				&lt;WWISE_EVENT_SMALL_KNOB&gt;AS580_knob_turn&lt;/WWISE_EVENT_SMALL_KNOB&gt;
				&lt;WWISE_EVENT_PUSH_1&gt;AS580_knob_push_button_on&lt;/WWISE_EVENT_PUSH_1&gt;
				&lt;WWISE_EVENT_PUSH_2&gt;AS580_knob_push_button_off&lt;/WWISE_EVENT_PUSH_2&gt;
				&lt;COUNT&gt;36&lt;/COUNT&gt;
				&lt;NODE_ID_RIGHT_OUTER_KNOB&gt;AS580_KNOB_01#SUFFIX_ID#&lt;/NODE_ID_RIGHT_OUTER_KNOB&gt;
				&lt;ANIM_NAME_RIGHT_OUTER_KNOB&gt;AS580_KNOB_01#SUFFIX_ID#&lt;/ANIM_NAME_RIGHT_OUTER_KNOB&gt;
				&lt;NODE_ID_RIGHT_INNER_KNOB&gt;AS580_KNOB_01_SMALL#SUFFIX_ID#&lt;/NODE_ID_RIGHT_INNER_KNOB&gt;
				&lt;ANIM_NAME_RIGHT_INNER_KNOB&gt;AS580_KNOB_01_SMALL#SUFFIX_ID#&lt;/ANIM_NAME_RIGHT_INNER_KNOB&gt;
				&lt;ANIM_NAME_RIGHT_INNER_KNOB_PUSH&gt;AS580_KNOB_01_SMALL_PUSH#SUFFIX_ID#&lt;/ANIM_NAME_RIGHT_INNER_KNOB_PUSH&gt;
				&lt;NODE_ID_LEFT_JOYSTICK&gt;AS580_KNOB_02#SUFFIX_ID#&lt;/NODE_ID_LEFT_JOYSTICK&gt;
				&lt;PAN_NODE_ID_LEFT_JOYSTICK&gt;AS580_Joystick_Range_Pan#SUFFIX_ID#&lt;/PAN_NODE_ID_LEFT_JOYSTICK&gt;
				&lt;ANIM_NAME_LEFT_JOYSTICK_KNOB&gt;AS580_KNOB_02#SUFFIX_ID#&lt;/ANIM_NAME_LEFT_JOYSTICK_KNOB&gt;
				&lt;ANIM_NAME_LEFT_JOYSTICK_PUSH&gt;AS580_Joystick_Range_Push#SUFFIX_ID#&lt;/ANIM_NAME_LEFT_JOYSTICK_PUSH&gt;
				&lt;ANIM_NAME_LEFT_JOYSTICK_L_R&gt;AS580_Joystick_Range_L_R#SUFFIX_ID#&lt;/ANIM_NAME_LEFT_JOYSTICK_L_R&gt;
				&lt;ANIM_NAME_LEFT_JOYSTICK_DN_UP&gt;AS580_Joystick_Range_DN_UP#SUFFIX_ID#&lt;/ANIM_NAME_LEFT_JOYSTICK_DN_UP&gt;
				&lt;NODE_ID_MIDDLE_KNOB&gt;AS580_KNOB_03#SUFFIX_ID#&lt;/NODE_ID_MIDDLE_KNOB&gt;
				&lt;ANIM_NAME_MIDDLE_KNOB&gt;AS580_KNOB_03#SUFFIX_ID#&lt;/ANIM_NAME_MIDDLE_KNOB&gt;
				&lt;ANIM_NAME_MIDDLE_KNOB_PUSH&gt;AS580_KNOB_03_SMALL_PUSH#SUFFIX_ID#&lt;/ANIM_NAME_MIDDLE_KNOB_PUSH&gt;
				&lt;LONG_CLICK_TIME&gt;2&lt;/LONG_CLICK_TIME&gt;

				&lt;JOYSTICK_THRESHOLD_X_INPUT&gt;0.1&lt;/JOYSTICK_THRESHOLD_X_INPUT&gt;
				&lt;JOYSTICK_THRESHOLD_X_MOUSE&gt;0.01&lt;/JOYSTICK_THRESHOLD_X_MOUSE&gt;
				&lt;JOYSTICK_THRESHOLD_Y_INPUT&gt;0.1&lt;/JOYSTICK_THRESHOLD_Y_INPUT&gt;
				&lt;JOYSTICK_THRESHOLD_Y_MOUSE&gt;0.01&lt;/JOYSTICK_THRESHOLD_Y_MOUSE&gt;

				&lt;Condition Valid=&quot;NO_KNOB_BACKLIGHT&quot;&gt;
					&lt;False&gt;
						&lt;NODE_ID_RIGHT_OUTER_KNOB_BACKLIGHT&gt;AS580_KNOB_01_BACKLIGHT#SUFFIX_ID#&lt;/NODE_ID_RIGHT_OUTER_KNOB_BACKLIGHT&gt;
						&lt;NODE_ID_MIDDLE_KNOB_BACKLIGHT&gt;AS580_KNOB_03_BACKLIGHT#SUFFIX_ID#&lt;/NODE_ID_MIDDLE_KNOB_BACKLIGHT&gt;
						&lt;NODE_ID_LEFT_JOYSTICK_BACKLIGHT&gt;AS580_KNOB_02_BACKLIGHT#SUFFIX_ID#&lt;/NODE_ID_LEFT_JOYSTICK_BACKLIGHT&gt;
					&lt;/False&gt;
				&lt;/Condition&gt;
			&lt;/Parameters&gt;

			&lt;Component ID=&quot;#NODE_ID_RIGHT_OUTER_KNOB#&quot; Node=&quot;#NODE_ID_RIGHT_OUTER_KNOB#&quot;&gt;
				&lt;Parameters Type=&quot;Override&quot;&gt;
					&lt;KNOB_ID&gt;Right_Outer_Knob&lt;/KNOB_ID&gt;
				&lt;/Parameters&gt;
				&lt;Parameters Type=&quot;Override&quot;&gt;
					&lt;TOOLTIP_TITLE&gt;@TT_Package.AS570_RIGHT_OUTER_KNOB_TITLE&lt;/TOOLTIP_TITLE&gt;
					&lt;TOOLTIP_ENTRY_0&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/TOOLTIP_ENTRY_0&gt;
				&lt;/Parameters&gt;
				&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
					&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_RightKnob_Large_INC) } els{ (&amp;gt;H:#KEY_PREFIX#_RightKnob_Large_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
					&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS430_KNOB_MHZ_ACTION&lt;/TT_DESCRIPTION_ID&gt;
				&lt;/UseInputEvent&gt;
				&lt;UseTemplate Name=&quot;ASOBO_GT_Knob_Infinite&quot;&gt;
					&lt;ANIM_NAME&gt;#ANIM_NAME_RIGHT_OUTER_KNOB#&lt;/ANIM_NAME&gt;
					&lt;PART_ID&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/PART_ID&gt;
					&lt;CLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Inc)&lt;/CLOCKWISE_CODE&gt;
					&lt;ANTICLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Dec)&lt;/ANTICLOCKWISE_CODE&gt;
					&lt;WWISE_EVENT&gt;#WWISE_EVENT_LARGE_KNOB#&lt;/WWISE_EVENT&gt;
					&lt;THRESHOLD_INPUT&gt;0.0005&lt;/THRESHOLD_INPUT&gt;
					&lt;THRESHOLD_MOUSE&gt;0.005&lt;/THRESHOLD_MOUSE&gt;
				&lt;/UseTemplate&gt;
			&lt;/Component&gt;

			&lt;Condition NotEmpty=&quot;NODE_ID_RIGHT_OUTER_KNOB_BACKLIGHT&quot;&gt;
				&lt;Component ID=&quot;#NODE_ID_RIGHT_OUTER_KNOB_BACKLIGHT#&quot; Node=&quot;#NODE_ID_RIGHT_OUTER_KNOB_BACKLIGHT#&quot;&gt;
					&lt;UseTemplate Name=&quot;ASOBO_GT_Emissive_Gauge&quot;&gt;
						&lt;EMISSIVE_CODE&gt;#KNOB_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
					&lt;/UseTemplate&gt;
				&lt;/Component&gt;
			&lt;/Condition&gt;

			&lt;Component ID=&quot;#NODE_ID_RIGHT_INNER_KNOB#&quot; Node=&quot;#NODE_ID_RIGHT_INNER_KNOB#&quot;&gt;
				&lt;Parameters Type=&quot;Override&quot;&gt;
					&lt;KNOB_ID&gt;Right_Inner_Knob&lt;/KNOB_ID&gt;
					&lt;BTN_ID_EXTERNAL&gt;Right_Inner_Knob_Button&lt;/BTN_ID_EXTERNAL&gt;
				&lt;/Parameters&gt;
				&lt;Parameters Type=&quot;Override&quot;&gt;
					&lt;TOOLTIP_TITLE&gt;@TT_Package.AS570_RIGHT_INNER_KNOB_TITLE&lt;/TOOLTIP_TITLE&gt;
					&lt;TOOLTIP_ENTRY_0&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/TOOLTIP_ENTRY_0&gt;
					&lt;TOOLTIP_ENTRY_1&gt;#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#&lt;/TOOLTIP_ENTRY_1&gt;
				&lt;/Parameters&gt;
				&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
					&lt;TT_INTERACTION&gt;PRIMARY_DOWN+SECONDARY_DOWN&lt;/TT_INTERACTION&gt;
					&lt;TT_INTERACTION_LOCKABLE&gt;PRIMARY_DOWN&lt;/TT_INTERACTION_LOCKABLE&gt;
					&lt;BTN_ID&gt;#BTN_ID_EXTERNAL#&lt;/BTN_ID&gt;
					&lt;!-- Configure event processing --&gt;
					&lt;SET_ARG_COUNT&gt;2&lt;/SET_ARG_COUNT&gt;&lt;!-- p0: Press/Release, p1:PressDuration, 0 = infinite (if pressing) --&gt;
					&lt;SET_STATE_EXTERNAL&gt;p0 sp0
						l0 0 == if{ (O:_PressTime) 0 &amp;gt; if{ (E:SIMULATION TIME, second) (O:_PressTime) - #LONG_CLICK_TIME# &amp;lt; if{ (&amp;gt;H:#KEY_PREFIX#_RightKnob_Push) 0 (&amp;gt;O:_PressTime) } els{ (&amp;gt;H:#KEY_PREFIX#_RightKnob_Push_Long) 0 (&amp;gt;O:_PressTime) } } }
						l0 1 == if{ (E:SIMULATION TIME, second) (&amp;gt;O:_PressTime) p1 (&amp;gt;O:_PressForDuration) }
					&lt;/SET_STATE_EXTERNAL&gt;
					&lt;ANIM&gt;EXTERNAL&lt;/ANIM&gt;
					&lt;BINDING_INC_0&gt;Push&lt;/BINDING_INC_0&gt;
					&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
					&lt;BINDING_DEC_0&gt;Release&lt;/BINDING_DEC_0&gt;
					&lt;BINDING_DEC_0_PARAM_0&gt;0&lt;/BINDING_DEC_0_PARAM_0&gt;
					&lt;!-- Configure binding for longpress event --&gt;
					&lt;BINDING_SET_0&gt;Push_Long&lt;/BINDING_SET_0&gt;
					&lt;BINDING_SET_0_PARAM_0&gt;1&lt;/BINDING_SET_0_PARAM_0&gt;
					&lt;BINDING_SET_0_PARAM_1&gt;#LONG_CLICK_TIME#&lt;/BINDING_SET_0_PARAM_1&gt;
					&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS580_UPPER_KNOB_INNER_ACTION_PUSH&lt;/TT_DESCRIPTION_ID&gt;
				&lt;/UseInputEvent&gt;
				&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
					&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_RightKnob_Small_INC) } els{ (&amp;gt;H:#KEY_PREFIX#_RightKnob_Small_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
					&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS430_KNOB_MHZ_ACTION&lt;/TT_DESCRIPTION_ID&gt;
				&lt;/UseInputEvent&gt;
				&lt;UseTemplate Name=&quot;ASOBO_GT_Knob_Infinite_Push_Timed&quot;&gt;
					&lt;CURSOR_LEFT&gt;TurnLeftSmall&lt;/CURSOR_LEFT&gt;
					&lt;CURSOR_RIGHT&gt;TurnRightSmall&lt;/CURSOR_RIGHT&gt;
					&lt;ANIM_NAME_KNOB&gt;#ANIM_NAME_RIGHT_INNER_KNOB#&lt;/ANIM_NAME_KNOB&gt;
					&lt;ANIM_NAME_PUSH&gt;#ANIM_NAME_RIGHT_INNER_KNOB_PUSH#&lt;/ANIM_NAME_PUSH&gt;
					&lt;PART_ID&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/PART_ID&gt;
					&lt;CLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Inc)&lt;/CLOCKWISE_CODE&gt;
					&lt;ANTICLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Dec)&lt;/ANTICLOCKWISE_CODE&gt;
					&lt;LEFT_SINGLE_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#_Push)&lt;/LEFT_SINGLE_CODE&gt;
					&lt;LEFT_LEAVE_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#_Release)&lt;/LEFT_LEAVE_CODE&gt;
					&lt;TIMER_EVENTS_HANDLED_EXTERNALLY&gt;True&lt;/TIMER_EVENTS_HANDLED_EXTERNALLY&gt;
					&lt;LOCKABLE_EVENT_SECONDARY&gt;LeftRelease&lt;/LOCKABLE_EVENT_SECONDARY&gt;
					&lt;NO_LOCK_EVENT_SECONDARY&gt;RightRelease&lt;/NO_LOCK_EVENT_SECONDARY&gt;
					&lt;MOUSEFLAGS_DRAG_IM&gt;RightAll+LeftAll+Wheel+Lock+Unlock&lt;/MOUSEFLAGS_DRAG_IM&gt;
					&lt;WWISE_EVENT&gt;#WWISE_EVENT_SMALL_KNOB#&lt;/WWISE_EVENT&gt;
					&lt;WWISE_EVENT_1&gt;#WWISE_EVENT_PUSH_1#&lt;/WWISE_EVENT_1&gt;
					&lt;WWISE_EVENT_2&gt;#WWISE_EVENT_PUSH_2#&lt;/WWISE_EVENT_2&gt;
					&lt;THRESHOLD_X_INPUT&gt;0.05&lt;/THRESHOLD_X_INPUT&gt;
					&lt;THRESHOLD_X_MOUSE&gt;0.001&lt;/THRESHOLD_X_MOUSE&gt;
				&lt;/UseTemplate&gt;
			&lt;/Component&gt;
			&lt;UseTemplate Name=&quot;ASOBO_GT_Interaction_Tooltip&quot;&gt;
				&lt;NODE_ID&gt;#NODE_ID_RIGHT_OUTER_KNOB#&lt;/NODE_ID&gt;
			&lt;/UseTemplate&gt;

			&lt;Component ID=&quot;#NODE_ID_MIDDLE_KNOB#&quot; Node=&quot;#NODE_ID_MIDDLE_KNOB#&quot;&gt;
				&lt;Parameters Type=&quot;Override&quot;&gt;
					&lt;KNOB_ID&gt;Middle_Knob&lt;/KNOB_ID&gt;
					&lt;BTN_ID_EXTERNAL&gt;Middle_Knob_Button&lt;/BTN_ID_EXTERNAL&gt;
				&lt;/Parameters&gt;
				&lt;Parameters Type=&quot;Override&quot;&gt;
					&lt;TOOLTIP_TITLE&gt;@TT_Package.AS570_MIDDLE_KNOB_TITLE&lt;/TOOLTIP_TITLE&gt;
					&lt;TOOLTIP_ENTRY_0&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/TOOLTIP_ENTRY_0&gt;
				&lt;/Parameters&gt;
				&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
					&lt;BTN_ID&gt;#BTN_ID_EXTERNAL#&lt;/BTN_ID&gt;
					&lt;ANIM&gt;HOLD&lt;/ANIM&gt;
					&lt;ANIM_VAR&gt;_PushAnimVar&lt;/ANIM_VAR&gt;
					&lt;TT_INTERACTION&gt;PRIMARY_DOWN+SECONDARY_DOWN&lt;/TT_INTERACTION&gt;
					&lt;TT_INTERACTION_LOCKABLE&gt;PRIMARY_DOWN&lt;/TT_INTERACTION_LOCKABLE&gt;
					&lt;BINDING_INC_0&gt;Push&lt;/BINDING_INC_0&gt;
					&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
					&lt;SET_STATE_EXTERNAL&gt;p0 if{ (&amp;gt;H:#KEY_PREFIX#_MiddleKnob_Push) }&lt;/SET_STATE_EXTERNAL&gt;
				&lt;/UseInputEvent&gt;
				&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
					&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_MiddleKnob_INC) } els{ (&amp;gt;H:#KEY_PREFIX#_MiddleKnob_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
					&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS570_MIDDLE_KNOB_ACTION&lt;/TT_DESCRIPTION_ID&gt;
				&lt;/UseInputEvent&gt;
				&lt;UseTemplate Name=&quot;ASOBO_GT_Knob_Infinite_Push&quot;&gt;
					&lt;ANIM_NAME_KNOB&gt;#ANIM_NAME_MIDDLE_KNOB#&lt;/ANIM_NAME_KNOB&gt;
					&lt;ANIM_NAME_PUSH&gt;#ANIM_NAME_MIDDLE_KNOB_PUSH#&lt;/ANIM_NAME_PUSH&gt;
					&lt;PART_ID&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/PART_ID&gt;
					&lt;CLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Inc)&lt;/CLOCKWISE_CODE&gt;
					&lt;ANTICLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Dec)&lt;/ANTICLOCKWISE_CODE&gt;
					&lt;LEFT_SINGLE_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#_Push)&lt;/LEFT_SINGLE_CODE&gt;
					&lt;WWISE_EVENT&gt;#WWISE_EVENT_SMALL_KNOB#&lt;/WWISE_EVENT&gt;
					&lt;WWISE_EVENT_1&gt;#WWISE_EVENT_PUSH_1#&lt;/WWISE_EVENT_1&gt;
					&lt;WWISE_EVENT_2&gt;#WWISE_EVENT_PUSH_2#&lt;/WWISE_EVENT_2&gt;
					&lt;THRESHOLD_MOUSE&gt;0.01&lt;/THRESHOLD_MOUSE&gt;
					&lt;THRESHOLD_INPUT&gt;0.0005&lt;/THRESHOLD_INPUT&gt;
				&lt;/UseTemplate&gt;
			&lt;/Component&gt;

			&lt;Condition NotEmpty=&quot;NODE_ID_MIDDLE_KNOB_BACKLIGHT&quot;&gt;
				&lt;Component ID=&quot;#NODE_ID_MIDDLE_KNOB_BACKLIGHT#&quot; Node=&quot;#NODE_ID_MIDDLE_KNOB_BACKLIGHT#&quot;&gt;
					&lt;UseTemplate Name=&quot;ASOBO_GT_Emissive_Gauge&quot;&gt;
						&lt;EMISSIVE_CODE&gt;#KNOB_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
					&lt;/UseTemplate&gt;
				&lt;/Component&gt;
			&lt;/Condition&gt;

			&lt;UseTemplate Name=&quot;WT_G3000_GTC_Joystick_Template&quot;&gt;
				&lt;NODE_ID&gt;#NODE_ID_LEFT_JOYSTICK#&lt;/NODE_ID&gt;
				&lt;PAN_NODE_ID&gt;#PAN_NODE_ID_LEFT_JOYSTICK#&lt;/PAN_NODE_ID&gt;
				&lt;ANIM_NAME_L_R&gt;#ANIM_NAME_LEFT_JOYSTICK_L_R#&lt;/ANIM_NAME_L_R&gt;
				&lt;ANIM_NAME_DN_UP&gt;#ANIM_NAME_LEFT_JOYSTICK_DN_UP#&lt;/ANIM_NAME_DN_UP&gt;
				&lt;ANIM_NAME_KNOB&gt;#ANIM_NAME_LEFT_JOYSTICK_KNOB#&lt;/ANIM_NAME_KNOB&gt;
				&lt;ANIM_NAME_PUSH&gt;#ANIM_NAME_LEFT_JOYSTICK_PUSH#&lt;/ANIM_NAME_PUSH&gt;

				&lt;Condition Valid=&quot;LEFT_JOYSTICK_INVERT_ANIM_L_R&quot;&gt;
					&lt;INVERT_ANIM_L_R&gt;True&lt;/INVERT_ANIM_L_R&gt;
				&lt;/Condition&gt;
				&lt;Condition Valid=&quot;LEFT_JOYSTICK_INVERT_ANIM_DN_UP&quot;&gt;
					&lt;INVERT_ANIM_DN_UP&gt;True&lt;/INVERT_ANIM_DN_UP&gt;
				&lt;/Condition&gt;

				&lt;THRESHOLD_X_INPUT&gt;#JOYSTICK_THRESHOLD_X_INPUT#&lt;/THRESHOLD_X_INPUT&gt;
				&lt;THRESHOLD_X_MOUSE&gt;#JOYSTICK_THRESHOLD_X_MOUSE#&lt;/THRESHOLD_X_MOUSE&gt;
				&lt;THRESHOLD_Y_INPUT&gt;#JOYSTICK_THRESHOLD_Y_INPUT#&lt;/THRESHOLD_Y_INPUT&gt;
				&lt;THRESHOLD_Y_MOUSE&gt;#JOYSTICK_THRESHOLD_Y_MOUSE#&lt;/THRESHOLD_Y_MOUSE&gt;
			&lt;/UseTemplate&gt;

			&lt;Condition NotEmpty=&quot;NODE_ID_LEFT_JOYSTICK_BACKLIGHT&quot;&gt;
				&lt;Component ID=&quot;#NODE_ID_LEFT_JOYSTICK_BACKLIGHT#&quot; Node=&quot;#NODE_ID_LEFT_JOYSTICK_BACKLIGHT#&quot;&gt;
					&lt;UseTemplate Name=&quot;ASOBO_GT_Emissive_Gauge&quot;&gt;
						&lt;EMISSIVE_CODE&gt;#KNOB_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
					&lt;/UseTemplate&gt;
				&lt;/Component&gt;
			&lt;/Condition&gt;
		&lt;/Component&gt;
	&lt;/Template&gt;

	&lt;Template Name=&quot;WT_G3000_GTC_Joystick_Template&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;NODE_ID&gt;AS580_KNOB_02#SUFFIX_ID#&lt;/NODE_ID&gt;
			&lt;PAN_NODE_ID&gt;AS580_Joystick_Range_Pan#SUFFIX_ID#&lt;/PAN_NODE_ID&gt;
			&lt;ANIM_NAME_L_R&gt;AS580_Joystick_Range_L_R#SUFFIX_ID#&lt;/ANIM_NAME_L_R&gt;
			&lt;ANIM_NAME_DN_UP&gt;AS580_Joystick_Range_DN_UP#SUFFIX_ID#&lt;/ANIM_NAME_DN_UP&gt;
			&lt;ANIM_NAME_KNOB&gt;AS580_Knob_02#SUFFIX_ID#&lt;/ANIM_NAME_KNOB&gt;
			&lt;ANIM_NAME_PUSH&gt;AS580_Joystick_Range_Push#SUFFIX_ID#&lt;/ANIM_NAME_PUSH&gt;

			&lt;THRESHOLD_X_INPUT&gt;0.1&lt;/THRESHOLD_X_INPUT&gt;
			&lt;THRESHOLD_X_MOUSE&gt;0.01&lt;/THRESHOLD_X_MOUSE&gt;
			&lt;THRESHOLD_Y_INPUT&gt;0.1&lt;/THRESHOLD_Y_INPUT&gt;
			&lt;THRESHOLD_Y_MOUSE&gt;0.01&lt;/THRESHOLD_Y_MOUSE&gt;
		&lt;/Parameters&gt;
		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;KNOB_X_ID&gt;Joystick_Range_Pan_X&lt;/KNOB_X_ID&gt;
			&lt;KNOB_Y_ID&gt;Joystick_Range_Pan_Y&lt;/KNOB_Y_ID&gt;
			&lt;KNOB_ZOOM_ID&gt;Joystick_Range_Zoom&lt;/KNOB_ZOOM_ID&gt;
			&lt;BTN_ID_CURSOR&gt;Joystick_Range_Cursor&lt;/BTN_ID_CURSOR&gt;
		&lt;/Parameters&gt;
		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;JOYSTICK_X_CODE_LEFT&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_X_ID#_Left)&lt;/JOYSTICK_X_CODE_LEFT&gt;
			&lt;JOYSTICK_X_CODE_RIGHT&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_X_ID#_Right)&lt;/JOYSTICK_X_CODE_RIGHT&gt;
			&lt;JOYSTICK_Y_CODE_DOWN&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_Y_ID#_Down)&lt;/JOYSTICK_Y_CODE_DOWN&gt;
			&lt;JOYSTICK_Y_CODE_UP&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_Y_ID#_Up)&lt;/JOYSTICK_Y_CODE_UP&gt;
			&lt;WHEEL_UP_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ZOOM_ID#_Out)&lt;/WHEEL_UP_CODE&gt;
			&lt;WHEEL_DOWN_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ZOOM_ID#_In)&lt;/WHEEL_DOWN_CODE&gt;
			&lt;LEFT_SINGLE_CODE_DEFAULT_IM&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_CURSOR#_Push) &lt;/LEFT_SINGLE_CODE_DEFAULT_IM&gt;
		&lt;/Parameters&gt;

		&lt;Component ID=&quot;#NODE_ID#&quot; Node=&quot;#NODE_ID#&quot;&gt;
			&lt;Parameters Type=&quot;Override&quot;&gt;
				&lt;TOOLTIP_TITLE&gt;@TT_Package.AS570_JOYSTICK_TITLE&lt;/TOOLTIP_TITLE&gt;
				&lt;TOOLTIP_ENTRY_0&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_X_ID#&lt;/TOOLTIP_ENTRY_0&gt;
				&lt;TOOLTIP_ENTRY_1&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_Y_ID#&lt;/TOOLTIP_ENTRY_1&gt;
				&lt;TOOLTIP_ENTRY_2&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ZOOM_ID#&lt;/TOOLTIP_ENTRY_2&gt;
				&lt;TOOLTIP_ENTRY_3&gt;#INPUT_EVENT_ID_SOURCE#_#BTN_ID_CURSOR#&lt;/TOOLTIP_ENTRY_3&gt;
			&lt;/Parameters&gt;
			&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
				&lt;KNOB_ID&gt;#KNOB_X_ID#&lt;/KNOB_ID&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS570_JOYSTICK_ACTION&lt;/TT_DESCRIPTION_ID&gt;
				&lt;TT_ICON&gt;MOVE_AXIS_X&lt;/TT_ICON&gt;
				&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_Joystick_Right) } els{ (&amp;gt;H:#KEY_PREFIX#_Joystick_Left) }&lt;/SET_STATE_EXTERNAL&gt;
				&lt;BINDING_INC_0&gt;Right&lt;/BINDING_INC_0&gt;
				&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
				&lt;BINDING_DEC_0&gt;Left&lt;/BINDING_DEC_0&gt;
				&lt;BINDING_DEC_0_PARAM_0&gt;1&lt;/BINDING_DEC_0_PARAM_0&gt;
				&lt;NO_ANIM_VAR_UPDATE&gt;True&lt;/NO_ANIM_VAR_UPDATE&gt;
			&lt;/UseInputEvent&gt;
			&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
				&lt;KNOB_ID&gt;#KNOB_Y_ID#&lt;/KNOB_ID&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS570_JOYSTICK_POINTER_ACTION&lt;/TT_DESCRIPTION_ID&gt;
				&lt;TT_ICON&gt;MOVE_AXIS_Y&lt;/TT_ICON&gt;
				&lt;TT_INTERACTION&gt;PRIMARY_DOWN+Y_AXIS&lt;/TT_INTERACTION&gt;
				&lt;TT_INTERACTION_LOCKABLE&gt;Y_AXIS&lt;/TT_INTERACTION_LOCKABLE&gt;
				&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_Joystick_Up) } els{ (&amp;gt;H:#KEY_PREFIX#_Joystick_Down) }&lt;/SET_STATE_EXTERNAL&gt;
				&lt;BINDING_INC_0&gt;Up&lt;/BINDING_INC_0&gt;
				&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
				&lt;BINDING_DEC_0&gt;Down&lt;/BINDING_DEC_0&gt;
				&lt;BINDING_DEC_0_PARAM_0&gt;1&lt;/BINDING_DEC_0_PARAM_0&gt;
				&lt;NO_ANIM_VAR_UPDATE&gt;True&lt;/NO_ANIM_VAR_UPDATE&gt;
			&lt;/UseInputEvent&gt;
			&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
				&lt;KNOB_ID&gt;#KNOB_ZOOM_ID#&lt;/KNOB_ID&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS1000_PFD_JOYSTICK_RANGE_KNOB_ACTION&lt;/TT_DESCRIPTION_ID&gt;
				&lt;TT_INTERACTION&gt;PRIMARY_DOWN+INCREASE+DECREASE&lt;/TT_INTERACTION&gt;
				&lt;TT_INTERACTION_LOCKABLE&gt;INCREASE+DECREASE&lt;/TT_INTERACTION_LOCKABLE&gt;
				&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_Joystick_INC) } els{ (&amp;gt;H:#KEY_PREFIX#_Joystick_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
				&lt;BINDING_INC_0&gt;Out&lt;/BINDING_INC_0&gt;
				&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
				&lt;BINDING_DEC_0&gt;In&lt;/BINDING_DEC_0&gt;
				&lt;BINDING_DEC_0_PARAM_0&gt;1&lt;/BINDING_DEC_0_PARAM_0&gt;
			&lt;/UseInputEvent&gt;
			&lt;UseTemplate Name=&quot;ASOBO_AS1000_Push_Event_Only_Template&quot;&gt;
				&lt;BTN_ID&gt;#BTN_ID_CURSOR#&lt;/BTN_ID&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS580_LOWER_KNOB_ACTION_PUSH&lt;/TT_DESCRIPTION_ID&gt;
				&lt;SET_STATE_EXTERNAL&gt;(&amp;gt;H:#KEY_PREFIX#_Joystick_Push)&lt;/SET_STATE_EXTERNAL&gt;
				&lt;!--
				&lt;TT_VALUE&gt;(L:WTG3000_#FUNCTION#_MapShowCursor:#FUNCTION_ID#) if{ @TT_On } els{ @TT_Off }&lt;/TT_VALUE&gt;
				&lt;TT_VALUE_IS_DYNAMIC&gt;True&lt;/TT_VALUE_IS_DYNAMIC&gt;
				--&gt;
			&lt;/UseTemplate&gt;
			&lt;UseTemplate Name=&quot;ASOBO_GT_Joystick_Interaction_Knob&quot;&gt;
				&lt;!-- Spacial case for DRAG_IM to condense inputs to only one node --&gt;
				&lt;ID&gt;#INPUT_EVENT_ID_SOURCE#_Joystick&lt;/ID&gt;
				&lt;UPDATE_FREQUENCY&gt;20&lt;/UPDATE_FREQUENCY&gt;
				&lt;ADDITIONAL_EVENT_HANDLING&gt;(M:Event) &apos;LeftSingle&apos; &apos;RightSingle&apos; (M:InputType) 1 == ? scmi 0 == if{ (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_CURSOR#_Push) quit }&lt;/ADDITIONAL_EVENT_HANDLING&gt;
				&lt;MOUSEFLAGS_DRAG_IM&gt;RightSingle+LeftAll+Wheel+Lock+Unlock&lt;/MOUSEFLAGS_DRAG_IM&gt;
				&lt;COUNT&gt;18&lt;/COUNT&gt;
				&lt;WWISE_EVENT_1&gt;as3000_knob_push_button_on&lt;/WWISE_EVENT_1&gt;
				&lt;WWISE_EVENT_2&gt;as3000_knob_push_button_off&lt;/WWISE_EVENT_2&gt;
				&lt;WWISE_EVENT&gt;as3000_knob_turn&lt;/WWISE_EVENT&gt;
				&lt;WWISE_JOYSTICK_EVENT_L&gt;as3000_joystick&lt;/WWISE_JOYSTICK_EVENT_L&gt;
				&lt;WWISE_JOYSTICK_EVENT_R&gt;as3000_joystick&lt;/WWISE_JOYSTICK_EVENT_R &gt;
				&lt;WWISE_JOYSTICK_EVENT_UP&gt;as3000_joystick&lt;/WWISE_JOYSTICK_EVENT_UP&gt;
				&lt;WWISE_JOYSTICK_EVENT_DN&gt;as3000_joystick&lt;/WWISE_JOYSTICK_EVENT_DN&gt;
			&lt;/UseTemplate&gt;
		&lt;/Component&gt;

		&lt;!-- Required for legacy interaction mode compat --&gt;
		&lt;Component ID=&quot;#PAN_NODE_ID#&quot; Node=&quot;#PAN_NODE_ID#&quot;&gt;
			&lt;UseTemplate Name=&quot;ASOBO_GT_Joystick_Interaction_Pan&quot;&gt;
				&lt;WWISE_JOYSTICK_EVENT_L&gt;as3000_joystick&lt;/WWISE_JOYSTICK_EVENT_L&gt;
				&lt;WWISE_JOYSTICK_EVENT_R&gt;as3000_joystick&lt;/WWISE_JOYSTICK_EVENT_R &gt;
				&lt;WWISE_JOYSTICK_EVENT_UP&gt;as3000_joystick&lt;/WWISE_JOYSTICK_EVENT_UP&gt;
				&lt;WWISE_JOYSTICK_EVENT_DN&gt;as3000_joystick&lt;/WWISE_JOYSTICK_EVENT_DN&gt;
			&lt;/UseTemplate&gt;
		&lt;/Component&gt;
	&lt;/Template&gt;

	&lt;!-- Horizontal GTC (580) --&gt;

	&lt;Template Name=&quot;WT_G3000_GTC_Horizontal_SubTemplate&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;AS3000&gt;AS580&lt;/AS3000&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;FAILURE&gt;(A:CIRCUIT AVIONICS ON, Bool)&lt;/FAILURE&gt;
			&lt;ANIM_NEVER_FAILS&gt;True&lt;/ANIM_NEVER_FAILS&gt;
			&lt;INPUT_EVENT_ID_SOURCE&gt;AS3000_TSC_#ID#&lt;/INPUT_EVENT_ID_SOURCE&gt;
			&lt;SCREEN_NODE_ID&gt;AS3000_TSC_#ID#&lt;/SCREEN_NODE_ID&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;UseParametersFn Name=&quot;G3000_GTC_Backlight_Var&quot;&gt;
			&lt;/UseParametersFn&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;EMISSIVE_MIN&gt;0.02&lt;/EMISSIVE_MIN&gt;
			&lt;EMISSIVE_MAX&gt;1&lt;/EMISSIVE_MAX&gt;
			&lt;EMISSIVE_GAMMA&gt;2.2&lt;/EMISSIVE_GAMMA&gt;
			&lt;EMISSIVE_INPUT&gt;(#BACKLIGHT_VAR_TYPE#:#BACKLIGHT_VAR_NAME#)&lt;/EMISSIVE_INPUT&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;SCREEN_EMISSIVE_MIN&gt;#EMISSIVE_MIN#&lt;/SCREEN_EMISSIVE_MIN&gt;
			&lt;SCREEN_EMISSIVE_MAX&gt;#EMISSIVE_MAX#&lt;/SCREEN_EMISSIVE_MAX&gt;
			&lt;SCREEN_EMISSIVE_GAMMA&gt;#EMISSIVE_GAMMA#&lt;/SCREEN_EMISSIVE_GAMMA&gt;
			&lt;SCREEN_EMISSIVE_INPUT&gt;#EMISSIVE_INPUT#&lt;/SCREEN_EMISSIVE_INPUT&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;KNOB_EMISSIVE_MIN&gt;#EMISSIVE_MIN#&lt;/KNOB_EMISSIVE_MIN&gt;
			&lt;KNOB_EMISSIVE_MAX&gt;#EMISSIVE_MAX#&lt;/KNOB_EMISSIVE_MAX&gt;
			&lt;KNOB_EMISSIVE_GAMMA&gt;#EMISSIVE_GAMMA#&lt;/KNOB_EMISSIVE_GAMMA&gt;
			&lt;KNOB_EMISSIVE_INPUT&gt;#EMISSIVE_INPUT#&lt;/KNOB_EMISSIVE_INPUT&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;KEY_EMISSIVE_MIN&gt;#EMISSIVE_MIN#&lt;/KEY_EMISSIVE_MIN&gt;
			&lt;KEY_EMISSIVE_MAX&gt;#EMISSIVE_MAX#&lt;/KEY_EMISSIVE_MAX&gt;
			&lt;KEY_EMISSIVE_GAMMA&gt;#EMISSIVE_GAMMA#&lt;/KEY_EMISSIVE_GAMMA&gt;
			&lt;KEY_EMISSIVE_INPUT&gt;#EMISSIVE_INPUT#&lt;/KEY_EMISSIVE_INPUT&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;UseParametersFn Name=&quot;G3000_Emissive_Power_Curve&quot;&gt;
				&lt;PREFIX&gt;SCREEN&lt;/PREFIX&gt;
			&lt;/UseParametersFn&gt;
			&lt;UseParametersFn Name=&quot;G3000_Emissive_Power_Curve&quot;&gt;
				&lt;PREFIX&gt;KNOB&lt;/PREFIX&gt;
			&lt;/UseParametersFn&gt;
			&lt;UseParametersFn Name=&quot;G3000_Emissive_Power_Curve&quot;&gt;
				&lt;PREFIX&gt;KEY&lt;/PREFIX&gt;
			&lt;/UseParametersFn&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;TOOLTIP_TITLE_SOFTKEY_1&gt;@TT_Package.AS580_PUSH_SOFTKEY_TITLE_PFD&lt;/TOOLTIP_TITLE_SOFTKEY_1&gt;
			&lt;TT_DESCRIPTION_ID_SOFTKEY_1&gt;@TT_Package.AS580_PUSH_SOFTKEY_ACTION_PFD&lt;/TT_DESCRIPTION_ID_SOFTKEY_1&gt;
			&lt;TOOLTIP_TITLE_SOFTKEY_2&gt;@TT_Package.AS580_PUSH_SOFTKEY_TITLE_MFD&lt;/TOOLTIP_TITLE_SOFTKEY_2&gt;
			&lt;TT_DESCRIPTION_ID_SOFTKEY_2&gt;@TT_Package.AS580_PUSH_SOFTKEY_ACTION_MFD&lt;/TT_DESCRIPTION_ID_SOFTKEY_2&gt;
			&lt;TOOLTIP_TITLE_SOFTKEY_3&gt;@TT_Package.AS580_PUSH_SOFTKEY_TITLE_NAV_COM&lt;/TOOLTIP_TITLE_SOFTKEY_3&gt;
			&lt;TT_DESCRIPTION_ID_SOFTKEY_3&gt;@TT_Package.AS580_PUSH_SOFTKEY_ACTION_NAV_COM&lt;/TT_DESCRIPTION_ID_SOFTKEY_3&gt;
		&lt;/Parameters&gt;

		&lt;UseTemplate Name=&quot;ASOBO_AS3000_TSC_Screen_Template&quot;&gt;
			&lt;NODE_ID&gt;#SCREEN_NODE_ID#&lt;/NODE_ID&gt;
			&lt;AS3000&gt;AS3000&lt;/AS3000&gt;
			&lt;USE_STATIC_SCREEN_EMISSIVE&gt;True&lt;/USE_STATIC_SCREEN_EMISSIVE&gt;
			&lt;EMISSIVE_CODE&gt;#SCREEN_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
		&lt;/UseTemplate&gt;

		&lt;Loop&gt;
			&lt;Setup&gt;
				&lt;Param&gt;KEY_ID&lt;/Param&gt;
				&lt;From&gt;1&lt;/From&gt;
				&lt;Inc&gt;1&lt;/Inc&gt;
				&lt;To&gt;3&lt;/To&gt;
			&lt;/Setup&gt;
			&lt;Do&gt;
				&lt;UseTemplate Name=&quot;ASOBO_AS3000_Softkey_Template&quot;&gt;
					&lt;NODE_ID&gt;AS580_Push_0#KEY_ID#_#DISPLAY_POS##SUFFIX_ID#&lt;/NODE_ID&gt;
					&lt;ANIM_NAME&gt;AS580_Push_0#KEY_ID#_#DISPLAY_POS##SUFFIX_ID#&lt;/ANIM_NAME&gt;
					&lt;PART_ID&gt;AS580_Push_0#KEY_ID#_#DISPLAY_POS#&lt;/PART_ID&gt;
					&lt;HTML_KEY&gt;AS3000_TSC_Horizontal_#ID#_SoftKey_#KEY_ID#&lt;/HTML_KEY&gt;
					&lt;BTN_ID&gt;Softkey_#KEY_ID#&lt;/BTN_ID&gt;
					&lt;EMISSIVE_CODE&gt;#KEY_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
					&lt;TOOLTIP_TITLE_SOFTKEY Process=&quot;Param&quot;&gt;TOOLTIP_TITLE_SOFTKEY_#KEY_ID#&lt;/TOOLTIP_TITLE_SOFTKEY&gt;
					&lt;TT_DESCRIPTION_ID_SOFTKEY Process=&quot;Param&quot;&gt;TT_DESCRIPTION_ID_SOFTKEY_#KEY_ID#&lt;/TT_DESCRIPTION_ID_SOFTKEY&gt;
					&lt;TT_DESCRIPTION_INDEX/&gt;
				&lt;/UseTemplate&gt;
			&lt;/Do&gt;
		&lt;/Loop&gt;
		&lt;Component ID=&quot;AS580_Knobs_#ID#&quot;&gt;
			&lt;Parameters Type=&quot;Default&quot;&gt;
				&lt;WWISE_EVENT_LARGE_KNOB&gt;AS580_big_knob_turn&lt;/WWISE_EVENT_LARGE_KNOB&gt;
				&lt;WWISE_EVENT_SMALL_KNOB&gt;AS580_knob_turn&lt;/WWISE_EVENT_SMALL_KNOB&gt;
				&lt;WWISE_EVENT_PUSH_1&gt;AS580_knob_push_button_on&lt;/WWISE_EVENT_PUSH_1&gt;
				&lt;WWISE_EVENT_PUSH_2&gt;AS580_knob_push_button_off&lt;/WWISE_EVENT_PUSH_2&gt;
				&lt;COUNT&gt;36&lt;/COUNT&gt;
				&lt;NODE_ID_LARGE_KNOB&gt;AS580_KNOB_01_#DISPLAY_POS#&lt;/NODE_ID_LARGE_KNOB&gt;
				&lt;ANIM_NAME_LARGE_KNOB&gt;AS580_KNOB_01_#DISPLAY_POS#&lt;/ANIM_NAME_LARGE_KNOB&gt;
				&lt;NODE_ID_SMALL_KNOB&gt;AS580_KNOB_01_SMALL_#DISPLAY_POS#&lt;/NODE_ID_SMALL_KNOB&gt;
				&lt;ANIM_NAME_SMALL_KNOB&gt;AS580_KNOB_01_SMALL_#DISPLAY_POS#&lt;/ANIM_NAME_SMALL_KNOB&gt;
				&lt;ANIM_NAME_SMALL_KNOB_PUSH&gt;AS580_Push_KNOB_01_SMALL_#DISPLAY_POS#&lt;/ANIM_NAME_SMALL_KNOB_PUSH&gt;
				&lt;NODE_ID_LOWER_KNOB&gt;AS580_KNOB_02_#DISPLAY_POS#&lt;/NODE_ID_LOWER_KNOB&gt;
				&lt;ANIM_NAME_LOWER_KNOB&gt;AS580_KNOB_02_#DISPLAY_POS#&lt;/ANIM_NAME_LOWER_KNOB&gt;
				&lt;ANIM_NAME_LOWER_KNOB_PUSH&gt;AS580_Push_KNOB_02_#DISPLAY_POS#&lt;/ANIM_NAME_LOWER_KNOB_PUSH&gt;
				&lt;LONG_CLICK_TIME&gt;2&lt;/LONG_CLICK_TIME&gt;

				&lt;Condition Valid=&quot;NO_KNOB_BACKLIGHT&quot;&gt;
					&lt;False&gt;
						&lt;NODE_ID_LARGE_KNOB_BACKLIGHT&gt;AS580_KNOB_01_BACKLIGHT_#DISPLAY_POS#&lt;/NODE_ID_LARGE_KNOB_BACKLIGHT&gt;
						&lt;NODE_ID_LOWER_KNOB_BACKLIGHT&gt;AS580_KNOB_02_BACKLIGHT_#DISPLAY_POS#&lt;/NODE_ID_LOWER_KNOB_BACKLIGHT&gt;
					&lt;/False&gt;
				&lt;/Condition&gt;
			&lt;/Parameters&gt;

			&lt;Component ID=&quot;#NODE_ID_LARGE_KNOB#&quot; Node=&quot;#NODE_ID_LARGE_KNOB#&quot;&gt;
				&lt;Parameters Type=&quot;Override&quot;&gt;
					&lt;KNOB_ID&gt;Frequency_Knob_Mhz&lt;/KNOB_ID&gt;
				&lt;/Parameters&gt;
				&lt;Parameters Type=&quot;Override&quot;&gt;
					&lt;TOOLTIP_TITLE&gt;@TT_Package.AS580_UPPER_KNOB_OUTER_TITLE&lt;/TOOLTIP_TITLE&gt;
					&lt;TOOLTIP_ENTRY_0&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/TOOLTIP_ENTRY_0&gt;
				&lt;/Parameters&gt;
				&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
					&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_TopKnob_Large_INC) } els{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_TopKnob_Large_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
					&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS580_UPPER_KNOB_ACTION&lt;/TT_DESCRIPTION_ID&gt;
				&lt;/UseInputEvent&gt;
				&lt;UseTemplate Name=&quot;ASOBO_GT_Knob_Infinite&quot;&gt;
					&lt;ANIM_NAME&gt;#ANIM_NAME_LARGE_KNOB#&lt;/ANIM_NAME&gt;
					&lt;PART_ID&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/PART_ID&gt;
					&lt;CLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Inc)&lt;/CLOCKWISE_CODE&gt;
					&lt;ANTICLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Dec)&lt;/ANTICLOCKWISE_CODE&gt;
					&lt;WWISE_EVENT&gt;#WWISE_EVENT_LARGE_KNOB#&lt;/WWISE_EVENT&gt;
					&lt;THRESHOLD_INPUT&gt;0.0005&lt;/THRESHOLD_INPUT&gt;
					&lt;THRESHOLD_MOUSE&gt;0.005&lt;/THRESHOLD_MOUSE&gt;
				&lt;/UseTemplate&gt;
			&lt;/Component&gt;

			&lt;Condition NotEmpty=&quot;NODE_ID_LARGE_KNOB_BACKLIGHT&quot;&gt;
				&lt;Component ID=&quot;#NODE_ID_LARGE_KNOB_BACKLIGHT#&quot; Node=&quot;#NODE_ID_LARGE_KNOB_BACKLIGHT#&quot;&gt;
					&lt;UseTemplate Name=&quot;ASOBO_GT_Emissive_Gauge&quot;&gt;
						&lt;EMISSIVE_CODE&gt;#KNOB_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
					&lt;/UseTemplate&gt;
				&lt;/Component&gt;
			&lt;/Condition&gt;

			&lt;Component ID=&quot;#NODE_ID_SMALL_KNOB#&quot; Node=&quot;#NODE_ID_SMALL_KNOB#&quot;&gt;
				&lt;Parameters Type=&quot;Override&quot;&gt;
					&lt;KNOB_ID&gt;Frequency_Knob_Khz&lt;/KNOB_ID&gt;
					&lt;BTN_ID_EXTERNAL&gt;Frequency_Swap&lt;/BTN_ID_EXTERNAL&gt;
				&lt;/Parameters&gt;
				&lt;Parameters Type=&quot;Override&quot;&gt;
					&lt;TOOLTIP_TITLE&gt;@TT_Package.AS580_UPPER_KNOB_INNER_TITLE&lt;/TOOLTIP_TITLE&gt;
					&lt;TOOLTIP_ENTRY_0&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/TOOLTIP_ENTRY_0&gt;
					&lt;TOOLTIP_ENTRY_1&gt;#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#&lt;/TOOLTIP_ENTRY_1&gt;
				&lt;/Parameters&gt;
				&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
					&lt;TT_INTERACTION&gt;PRIMARY_DOWN+SECONDARY_DOWN&lt;/TT_INTERACTION&gt;
					&lt;TT_INTERACTION_LOCKABLE&gt;PRIMARY_DOWN&lt;/TT_INTERACTION_LOCKABLE&gt;
					&lt;BTN_ID&gt;#BTN_ID_EXTERNAL#&lt;/BTN_ID&gt;
					&lt;!-- Configure event processing --&gt;
					&lt;SET_ARG_COUNT&gt;2&lt;/SET_ARG_COUNT&gt;&lt;!-- p0: Press/Release, p1:PressDuration, 0 = infinite (if pressing) --&gt;
					&lt;SET_STATE_EXTERNAL&gt;p0 sp0
						l0 0 == if{ (O:_PressTime) 0 &amp;gt; if{ (E:SIMULATION TIME, second) (O:_PressTime) - #LONG_CLICK_TIME# &amp;lt; if{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_TopKnob_Push) 0 (&amp;gt;O:_PressTime) } els{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_TopKnob_Push_Long) 0 (&amp;gt;O:_PressTime) } } }
						l0 1 == if{ (E:SIMULATION TIME, second) (&amp;gt;O:_PressTime) p1 (&amp;gt;O:_PressForDuration) }
					&lt;/SET_STATE_EXTERNAL&gt;
					&lt;ANIM&gt;EXTERNAL&lt;/ANIM&gt;
					&lt;BINDING_INC_0&gt;Push&lt;/BINDING_INC_0&gt;
					&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
					&lt;BINDING_DEC_0&gt;Release&lt;/BINDING_DEC_0&gt;
					&lt;BINDING_DEC_0_PARAM_0&gt;0&lt;/BINDING_DEC_0_PARAM_0&gt;
					&lt;!-- Configure binding for longpress event --&gt;
					&lt;BINDING_SET_0&gt;Push_Long&lt;/BINDING_SET_0&gt;
					&lt;BINDING_SET_0_PARAM_0&gt;1&lt;/BINDING_SET_0_PARAM_0&gt;
					&lt;BINDING_SET_0_PARAM_1&gt;#LONG_CLICK_TIME#&lt;/BINDING_SET_0_PARAM_1&gt;
					&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS580_UPPER_KNOB_INNER_ACTION_PUSH&lt;/TT_DESCRIPTION_ID&gt;
				&lt;/UseInputEvent&gt;
				&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
					&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_TopKnob_Small_INC) } els{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_TopKnob_Small_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
					&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS580_UPPER_KNOB_ACTION&lt;/TT_DESCRIPTION_ID&gt;
				&lt;/UseInputEvent&gt;
				&lt;UseTemplate Name=&quot;ASOBO_GT_Knob_Infinite_Push_Timed&quot;&gt;
					&lt;CURSOR_LEFT&gt;TurnLeftSmall&lt;/CURSOR_LEFT&gt;
					&lt;CURSOR_RIGHT&gt;TurnRightSmall&lt;/CURSOR_RIGHT&gt;
					&lt;ANIM_NAME_KNOB&gt;#ANIM_NAME_SMALL_KNOB#&lt;/ANIM_NAME_KNOB&gt;
					&lt;ANIM_NAME_PUSH&gt;#ANIM_NAME_SMALL_KNOB_PUSH#&lt;/ANIM_NAME_PUSH&gt;
					&lt;PART_ID&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/PART_ID&gt;
					&lt;CLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Inc)&lt;/CLOCKWISE_CODE&gt;
					&lt;ANTICLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Dec)&lt;/ANTICLOCKWISE_CODE&gt;
					&lt;LEFT_SINGLE_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#_Push)&lt;/LEFT_SINGLE_CODE&gt;
					&lt;LEFT_LEAVE_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#_Release)&lt;/LEFT_LEAVE_CODE&gt;
					&lt;TIMER_EVENTS_HANDLED_EXTERNALLY&gt;True&lt;/TIMER_EVENTS_HANDLED_EXTERNALLY&gt;
					&lt;LOCKABLE_EVENT_SECONDARY&gt;LeftRelease&lt;/LOCKABLE_EVENT_SECONDARY&gt;
					&lt;NO_LOCK_EVENT_SECONDARY&gt;RightRelease&lt;/NO_LOCK_EVENT_SECONDARY&gt;
					&lt;MOUSEFLAGS_DRAG_IM&gt;RightAll+LeftAll+Wheel+Lock+Unlock&lt;/MOUSEFLAGS_DRAG_IM&gt;
					&lt;WWISE_EVENT&gt;#WWISE_EVENT_SMALL_KNOB#&lt;/WWISE_EVENT&gt;
					&lt;WWISE_EVENT_1&gt;#WWISE_EVENT_PUSH_1#&lt;/WWISE_EVENT_1&gt;
					&lt;WWISE_EVENT_2&gt;#WWISE_EVENT_PUSH_2#&lt;/WWISE_EVENT_2&gt;
					&lt;THRESHOLD_X_INPUT&gt;0.05&lt;/THRESHOLD_X_INPUT&gt;
					&lt;THRESHOLD_X_MOUSE&gt;0.001&lt;/THRESHOLD_X_MOUSE&gt;
				&lt;/UseTemplate&gt;
			&lt;/Component&gt;

			&lt;Component ID=&quot;#NODE_ID_LOWER_KNOB#&quot; Node=&quot;#NODE_ID_LOWER_KNOB#&quot;&gt;
				&lt;Parameters Type=&quot;Override&quot;&gt;
					&lt;KNOB_ID&gt;Multifunction_Knob&lt;/KNOB_ID&gt;
					&lt;BTN_ID_EXTERNAL&gt;Multifunction_Knob_Button&lt;/BTN_ID_EXTERNAL&gt;
				&lt;/Parameters&gt;
				&lt;Parameters Type=&quot;Override&quot;&gt;
					&lt;TOOLTIP_TITLE&gt;@TT_Package.AS580_LOWER_KNOB_TITLE&lt;/TOOLTIP_TITLE&gt;
					&lt;TOOLTIP_ENTRY_0&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/TOOLTIP_ENTRY_0&gt;
					&lt;TOOLTIP_ENTRY_1&gt;#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#&lt;/TOOLTIP_ENTRY_1&gt;
				&lt;/Parameters&gt;
				&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
					&lt;BTN_ID&gt;#BTN_ID_EXTERNAL#&lt;/BTN_ID&gt;
					&lt;ANIM&gt;HOLD&lt;/ANIM&gt;
					&lt;ANIM_VAR&gt;_PushAnimVar&lt;/ANIM_VAR&gt;
					&lt;TT_INTERACTION&gt;PRIMARY_DOWN+SECONDARY_DOWN&lt;/TT_INTERACTION&gt;
					&lt;TT_INTERACTION_LOCKABLE&gt;PRIMARY_DOWN&lt;/TT_INTERACTION_LOCKABLE&gt;
					&lt;BINDING_INC_0&gt;Push&lt;/BINDING_INC_0&gt;
					&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
					&lt;SET_STATE_EXTERNAL&gt;p0 if{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_BottomKnob_Push) }&lt;/SET_STATE_EXTERNAL&gt;
					&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS580_LOWER_KNOB_ACTION_PUSH&lt;/TT_DESCRIPTION_ID&gt;
				&lt;/UseInputEvent&gt;
				&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
					&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_BottomKnob_Small_INC) } els{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_BottomKnob_Small_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
					&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS580_LOWER_KNOB_ACTION&lt;/TT_DESCRIPTION_ID&gt;
				&lt;/UseInputEvent&gt;
				&lt;UseTemplate Name=&quot;ASOBO_GT_Knob_Infinite_Push&quot;&gt;
					&lt;ANIM_NAME_KNOB&gt;#ANIM_NAME_LOWER_KNOB#&lt;/ANIM_NAME_KNOB&gt;
					&lt;ANIM_NAME_PUSH&gt;#ANIM_NAME_LOWER_KNOB_PUSH#&lt;/ANIM_NAME_PUSH&gt;
					&lt;PART_ID&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/PART_ID&gt;
					&lt;CLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Inc)&lt;/CLOCKWISE_CODE&gt;
					&lt;ANTICLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Dec)&lt;/ANTICLOCKWISE_CODE&gt;
					&lt;LEFT_SINGLE_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#_Push)&lt;/LEFT_SINGLE_CODE&gt;
					&lt;WWISE_EVENT&gt;#WWISE_EVENT_SMALL_KNOB#&lt;/WWISE_EVENT&gt;
					&lt;WWISE_EVENT_1&gt;#WWISE_EVENT_PUSH_1#&lt;/WWISE_EVENT_1&gt;
					&lt;WWISE_EVENT_2&gt;#WWISE_EVENT_PUSH_2#&lt;/WWISE_EVENT_2&gt;
				&lt;/UseTemplate&gt;
			&lt;/Component&gt;

			&lt;Condition NotEmpty=&quot;NODE_ID_LOWER_KNOB_BACKLIGHT&quot;&gt;
				&lt;Component ID=&quot;#NODE_ID_LOWER_KNOB_BACKLIGHT#&quot; Node=&quot;#NODE_ID_LOWER_KNOB_BACKLIGHT#&quot;&gt;
					&lt;UseTemplate Name=&quot;ASOBO_GT_Emissive_Gauge&quot;&gt;
						&lt;EMISSIVE_CODE&gt;#KNOB_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
					&lt;/UseTemplate&gt;
				&lt;/Component&gt;
			&lt;/Condition&gt;
		&lt;/Component&gt;
	&lt;/Template&gt;
&lt;/ModelBehaviors&gt;</div>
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
				<a href="../../../../../asobo/glasscockpit/as3000/">Asobo\GlassCockpit\AS3000.xml</a>
			</li>
			<li>
				ModelBehaviorFile: 
				<a href="../../../../../asobo/glasscockpit/inputs/as1000_inputs/">Asobo\GlassCockpit\Inputs\AS1000_Inputs.xml</a>
			</li>
			<li>
				RelativeFile: 
				<a href="../common/">Common.xml</a>
			</li>
		</ul>
		<h3>Templates</h3>
		<div class="collapsible">Template list</div>
		<div class="collapsibleContent">
			<ol class="minitoc-list">
				<li>
					<a href="#wt_g3000_gtc_template">WT_G3000_GTC_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_gtc_vertical_subtemplate">WT_G3000_GTC_Vertical_SubTemplate </a>
				</li>
				<li>
					<a href="#wt_g3000_gtc_joystick_template">WT_G3000_GTC_Joystick_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_gtc_horizontal_subtemplate">WT_G3000_GTC_Horizontal_SubTemplate </a>
				</li>
			</ol>
		</div>
		<ul>
			<li>
				<h4 id="wt_g3000_gtc_template">WT_G3000_GTC_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_GTC_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;ID&gt;1&lt;/ID&gt;
	&lt;/Parameters&gt;
	&lt;UseTemplate Name=&quot;ASOBO_GT_Helper_Suffix_ID_Appender&quot;&gt;
		&lt;Switch Param=&quot;ORIENTATION&quot;&gt;
			&lt;Case Value=&quot;Horizontal&quot;&gt;
				&lt;TEMPLATE_TO_CALL&gt;WT_G3000_GTC_Horizontal_SubTemplate&lt;/TEMPLATE_TO_CALL&gt;
			&lt;/Case&gt;
			&lt;Default&gt;
				&lt;TEMPLATE_TO_CALL&gt;WT_G3000_GTC_Vertical_SubTemplate&lt;/TEMPLATE_TO_CALL&gt;
			&lt;/Default&gt;
		&lt;/Switch&gt;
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
								<p class="mb_params">Condition: Switch(ORIENTATION)</p>
								<ul>
									
									<li>
										<div>
											<div class="collapsible">Case: Horizontal</div>
											<div class="collapsibleContent">
												<p class="mb_params">Parameters set:</p>
												<ul>
													<li>TEMPLATE_TO_CALL</li>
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
													<li>TEMPLATE_TO_CALL</li>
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
				<h4 id="wt_g3000_gtc_vertical_subtemplate">WT_G3000_GTC_Vertical_SubTemplate</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_GTC_Vertical_SubTemplate&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;AS3000&gt;AS580&lt;/AS3000&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;SCREEN_NODE_ID&gt;#AS3000#_Screen#SUFFIX_ID#&lt;/SCREEN_NODE_ID&gt;
		&lt;INPUT_EVENT_ID_SOURCE&gt;AS3000_TSC_Vertical#SUFFIX_ID#&lt;/INPUT_EVENT_ID_SOURCE&gt;
		&lt;KEY_PREFIX&gt;AS3000_TSC_Vertical_#ID#&lt;/KEY_PREFIX&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Override&quot;&gt;
		&lt;UseParametersFn Name=&quot;G3000_GTC_Backlight_Var&quot;/&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;EMISSIVE_MIN&gt;0.02&lt;/EMISSIVE_MIN&gt;
		&lt;EMISSIVE_MAX&gt;1&lt;/EMISSIVE_MAX&gt;
		&lt;EMISSIVE_GAMMA&gt;2.2&lt;/EMISSIVE_GAMMA&gt;
		&lt;EMISSIVE_INPUT&gt;(#BACKLIGHT_VAR_TYPE#:#BACKLIGHT_VAR_NAME#)&lt;/EMISSIVE_INPUT&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;SCREEN_EMISSIVE_MIN&gt;#EMISSIVE_MIN#&lt;/SCREEN_EMISSIVE_MIN&gt;
		&lt;SCREEN_EMISSIVE_MAX&gt;#EMISSIVE_MAX#&lt;/SCREEN_EMISSIVE_MAX&gt;
		&lt;SCREEN_EMISSIVE_GAMMA&gt;#EMISSIVE_GAMMA#&lt;/SCREEN_EMISSIVE_GAMMA&gt;
		&lt;SCREEN_EMISSIVE_INPUT&gt;#EMISSIVE_INPUT#&lt;/SCREEN_EMISSIVE_INPUT&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;KNOB_EMISSIVE_MIN&gt;#EMISSIVE_MIN#&lt;/KNOB_EMISSIVE_MIN&gt;
		&lt;KNOB_EMISSIVE_MAX&gt;#EMISSIVE_MAX#&lt;/KNOB_EMISSIVE_MAX&gt;
		&lt;KNOB_EMISSIVE_GAMMA&gt;#EMISSIVE_GAMMA#&lt;/KNOB_EMISSIVE_GAMMA&gt;
		&lt;KNOB_EMISSIVE_INPUT&gt;#EMISSIVE_INPUT#&lt;/KNOB_EMISSIVE_INPUT&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;UseParametersFn Name=&quot;G3000_Emissive_Power_Curve&quot;&gt;
			&lt;PREFIX&gt;SCREEN&lt;/PREFIX&gt;
		&lt;/UseParametersFn&gt;
		&lt;UseParametersFn Name=&quot;G3000_Emissive_Power_Curve&quot;&gt;
			&lt;PREFIX&gt;KNOB&lt;/PREFIX&gt;
		&lt;/UseParametersFn&gt;
	&lt;/Parameters&gt;
	&lt;UseTemplate Name=&quot;ASOBO_AS3000_TSC_Screen_Template&quot;&gt;
		&lt;NODE_ID&gt;#SCREEN_NODE_ID#&lt;/NODE_ID&gt;
		&lt;AS3000&gt;AS3000&lt;/AS3000&gt;
		&lt;EMISSIVE_CODE&gt;#SCREEN_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
	&lt;/UseTemplate&gt;
	&lt;Component ID=&quot;AS580_Knobs_#ID#&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;WWISE_EVENT_LARGE_KNOB&gt;AS580_big_knob_turn&lt;/WWISE_EVENT_LARGE_KNOB&gt;
			&lt;WWISE_EVENT_SMALL_KNOB&gt;AS580_knob_turn&lt;/WWISE_EVENT_SMALL_KNOB&gt;
			&lt;WWISE_EVENT_PUSH_1&gt;AS580_knob_push_button_on&lt;/WWISE_EVENT_PUSH_1&gt;
			&lt;WWISE_EVENT_PUSH_2&gt;AS580_knob_push_button_off&lt;/WWISE_EVENT_PUSH_2&gt;
			&lt;COUNT&gt;36&lt;/COUNT&gt;
			&lt;NODE_ID_RIGHT_OUTER_KNOB&gt;AS580_KNOB_01#SUFFIX_ID#&lt;/NODE_ID_RIGHT_OUTER_KNOB&gt;
			&lt;ANIM_NAME_RIGHT_OUTER_KNOB&gt;AS580_KNOB_01#SUFFIX_ID#&lt;/ANIM_NAME_RIGHT_OUTER_KNOB&gt;
			&lt;NODE_ID_RIGHT_INNER_KNOB&gt;AS580_KNOB_01_SMALL#SUFFIX_ID#&lt;/NODE_ID_RIGHT_INNER_KNOB&gt;
			&lt;ANIM_NAME_RIGHT_INNER_KNOB&gt;AS580_KNOB_01_SMALL#SUFFIX_ID#&lt;/ANIM_NAME_RIGHT_INNER_KNOB&gt;
			&lt;ANIM_NAME_RIGHT_INNER_KNOB_PUSH&gt;AS580_KNOB_01_SMALL_PUSH#SUFFIX_ID#&lt;/ANIM_NAME_RIGHT_INNER_KNOB_PUSH&gt;
			&lt;NODE_ID_LEFT_JOYSTICK&gt;AS580_KNOB_02#SUFFIX_ID#&lt;/NODE_ID_LEFT_JOYSTICK&gt;
			&lt;PAN_NODE_ID_LEFT_JOYSTICK&gt;AS580_Joystick_Range_Pan#SUFFIX_ID#&lt;/PAN_NODE_ID_LEFT_JOYSTICK&gt;
			&lt;ANIM_NAME_LEFT_JOYSTICK_KNOB&gt;AS580_KNOB_02#SUFFIX_ID#&lt;/ANIM_NAME_LEFT_JOYSTICK_KNOB&gt;
			&lt;ANIM_NAME_LEFT_JOYSTICK_PUSH&gt;AS580_Joystick_Range_Push#SUFFIX_ID#&lt;/ANIM_NAME_LEFT_JOYSTICK_PUSH&gt;
			&lt;ANIM_NAME_LEFT_JOYSTICK_L_R&gt;AS580_Joystick_Range_L_R#SUFFIX_ID#&lt;/ANIM_NAME_LEFT_JOYSTICK_L_R&gt;
			&lt;ANIM_NAME_LEFT_JOYSTICK_DN_UP&gt;AS580_Joystick_Range_DN_UP#SUFFIX_ID#&lt;/ANIM_NAME_LEFT_JOYSTICK_DN_UP&gt;
			&lt;NODE_ID_MIDDLE_KNOB&gt;AS580_KNOB_03#SUFFIX_ID#&lt;/NODE_ID_MIDDLE_KNOB&gt;
			&lt;ANIM_NAME_MIDDLE_KNOB&gt;AS580_KNOB_03#SUFFIX_ID#&lt;/ANIM_NAME_MIDDLE_KNOB&gt;
			&lt;ANIM_NAME_MIDDLE_KNOB_PUSH&gt;AS580_KNOB_03_SMALL_PUSH#SUFFIX_ID#&lt;/ANIM_NAME_MIDDLE_KNOB_PUSH&gt;
			&lt;LONG_CLICK_TIME&gt;2&lt;/LONG_CLICK_TIME&gt;
			&lt;JOYSTICK_THRESHOLD_X_INPUT&gt;0.1&lt;/JOYSTICK_THRESHOLD_X_INPUT&gt;
			&lt;JOYSTICK_THRESHOLD_X_MOUSE&gt;0.01&lt;/JOYSTICK_THRESHOLD_X_MOUSE&gt;
			&lt;JOYSTICK_THRESHOLD_Y_INPUT&gt;0.1&lt;/JOYSTICK_THRESHOLD_Y_INPUT&gt;
			&lt;JOYSTICK_THRESHOLD_Y_MOUSE&gt;0.01&lt;/JOYSTICK_THRESHOLD_Y_MOUSE&gt;
			&lt;Condition Valid=&quot;NO_KNOB_BACKLIGHT&quot;&gt;
				&lt;False&gt;
					&lt;NODE_ID_RIGHT_OUTER_KNOB_BACKLIGHT&gt;AS580_KNOB_01_BACKLIGHT#SUFFIX_ID#&lt;/NODE_ID_RIGHT_OUTER_KNOB_BACKLIGHT&gt;
					&lt;NODE_ID_MIDDLE_KNOB_BACKLIGHT&gt;AS580_KNOB_03_BACKLIGHT#SUFFIX_ID#&lt;/NODE_ID_MIDDLE_KNOB_BACKLIGHT&gt;
					&lt;NODE_ID_LEFT_JOYSTICK_BACKLIGHT&gt;AS580_KNOB_02_BACKLIGHT#SUFFIX_ID#&lt;/NODE_ID_LEFT_JOYSTICK_BACKLIGHT&gt;
				&lt;/False&gt;
			&lt;/Condition&gt;
		&lt;/Parameters&gt;
		&lt;Component ID=&quot;#NODE_ID_RIGHT_OUTER_KNOB#&quot; Node=&quot;#NODE_ID_RIGHT_OUTER_KNOB#&quot;&gt;
			&lt;Parameters Type=&quot;Override&quot;&gt;
				&lt;KNOB_ID&gt;Right_Outer_Knob&lt;/KNOB_ID&gt;
			&lt;/Parameters&gt;
			&lt;Parameters Type=&quot;Override&quot;&gt;
				&lt;TOOLTIP_TITLE&gt;@TT_Package.AS570_RIGHT_OUTER_KNOB_TITLE&lt;/TOOLTIP_TITLE&gt;
				&lt;TOOLTIP_ENTRY_0&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/TOOLTIP_ENTRY_0&gt;
			&lt;/Parameters&gt;
			&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
				&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_RightKnob_Large_INC) } els{ (&amp;gt;H:#KEY_PREFIX#_RightKnob_Large_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS430_KNOB_MHZ_ACTION&lt;/TT_DESCRIPTION_ID&gt;
			&lt;/UseInputEvent&gt;
			&lt;UseTemplate Name=&quot;ASOBO_GT_Knob_Infinite&quot;&gt;
				&lt;ANIM_NAME&gt;#ANIM_NAME_RIGHT_OUTER_KNOB#&lt;/ANIM_NAME&gt;
				&lt;PART_ID&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/PART_ID&gt;
				&lt;CLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Inc)&lt;/CLOCKWISE_CODE&gt;
				&lt;ANTICLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Dec)&lt;/ANTICLOCKWISE_CODE&gt;
				&lt;WWISE_EVENT&gt;#WWISE_EVENT_LARGE_KNOB#&lt;/WWISE_EVENT&gt;
				&lt;THRESHOLD_INPUT&gt;0.0005&lt;/THRESHOLD_INPUT&gt;
				&lt;THRESHOLD_MOUSE&gt;0.005&lt;/THRESHOLD_MOUSE&gt;
			&lt;/UseTemplate&gt;
		&lt;/Component&gt;
		&lt;Condition NotEmpty=&quot;NODE_ID_RIGHT_OUTER_KNOB_BACKLIGHT&quot;&gt;
			&lt;Component ID=&quot;#NODE_ID_RIGHT_OUTER_KNOB_BACKLIGHT#&quot; Node=&quot;#NODE_ID_RIGHT_OUTER_KNOB_BACKLIGHT#&quot;&gt;
				&lt;UseTemplate Name=&quot;ASOBO_GT_Emissive_Gauge&quot;&gt;
					&lt;EMISSIVE_CODE&gt;#KNOB_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
				&lt;/UseTemplate&gt;
			&lt;/Component&gt;
		&lt;/Condition&gt;
		&lt;Component ID=&quot;#NODE_ID_RIGHT_INNER_KNOB#&quot; Node=&quot;#NODE_ID_RIGHT_INNER_KNOB#&quot;&gt;
			&lt;Parameters Type=&quot;Override&quot;&gt;
				&lt;KNOB_ID&gt;Right_Inner_Knob&lt;/KNOB_ID&gt;
				&lt;BTN_ID_EXTERNAL&gt;Right_Inner_Knob_Button&lt;/BTN_ID_EXTERNAL&gt;
			&lt;/Parameters&gt;
			&lt;Parameters Type=&quot;Override&quot;&gt;
				&lt;TOOLTIP_TITLE&gt;@TT_Package.AS570_RIGHT_INNER_KNOB_TITLE&lt;/TOOLTIP_TITLE&gt;
				&lt;TOOLTIP_ENTRY_0&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/TOOLTIP_ENTRY_0&gt;
				&lt;TOOLTIP_ENTRY_1&gt;#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#&lt;/TOOLTIP_ENTRY_1&gt;
			&lt;/Parameters&gt;
			&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
				&lt;TT_INTERACTION&gt;PRIMARY_DOWN+SECONDARY_DOWN&lt;/TT_INTERACTION&gt;
				&lt;TT_INTERACTION_LOCKABLE&gt;PRIMARY_DOWN&lt;/TT_INTERACTION_LOCKABLE&gt;
				&lt;BTN_ID&gt;#BTN_ID_EXTERNAL#&lt;/BTN_ID&gt;
				&lt;SET_ARG_COUNT&gt;2&lt;/SET_ARG_COUNT&gt;
				&lt;SET_STATE_EXTERNAL&gt;p0 sp0
						l0 0 == if{ (O:_PressTime) 0 &amp;gt; if{ (E:SIMULATION TIME, second) (O:_PressTime) - #LONG_CLICK_TIME# &amp;lt; if{ (&amp;gt;H:#KEY_PREFIX#_RightKnob_Push) 0 (&amp;gt;O:_PressTime) } els{ (&amp;gt;H:#KEY_PREFIX#_RightKnob_Push_Long) 0 (&amp;gt;O:_PressTime) } } }
						l0 1 == if{ (E:SIMULATION TIME, second) (&amp;gt;O:_PressTime) p1 (&amp;gt;O:_PressForDuration) }
					&lt;/SET_STATE_EXTERNAL&gt;
				&lt;ANIM&gt;EXTERNAL&lt;/ANIM&gt;
				&lt;BINDING_INC_0&gt;Push&lt;/BINDING_INC_0&gt;
				&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
				&lt;BINDING_DEC_0&gt;Release&lt;/BINDING_DEC_0&gt;
				&lt;BINDING_DEC_0_PARAM_0&gt;0&lt;/BINDING_DEC_0_PARAM_0&gt;
				&lt;BINDING_SET_0&gt;Push_Long&lt;/BINDING_SET_0&gt;
				&lt;BINDING_SET_0_PARAM_0&gt;1&lt;/BINDING_SET_0_PARAM_0&gt;
				&lt;BINDING_SET_0_PARAM_1&gt;#LONG_CLICK_TIME#&lt;/BINDING_SET_0_PARAM_1&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS580_UPPER_KNOB_INNER_ACTION_PUSH&lt;/TT_DESCRIPTION_ID&gt;
			&lt;/UseInputEvent&gt;
			&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
				&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_RightKnob_Small_INC) } els{ (&amp;gt;H:#KEY_PREFIX#_RightKnob_Small_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS430_KNOB_MHZ_ACTION&lt;/TT_DESCRIPTION_ID&gt;
			&lt;/UseInputEvent&gt;
			&lt;UseTemplate Name=&quot;ASOBO_GT_Knob_Infinite_Push_Timed&quot;&gt;
				&lt;CURSOR_LEFT&gt;TurnLeftSmall&lt;/CURSOR_LEFT&gt;
				&lt;CURSOR_RIGHT&gt;TurnRightSmall&lt;/CURSOR_RIGHT&gt;
				&lt;ANIM_NAME_KNOB&gt;#ANIM_NAME_RIGHT_INNER_KNOB#&lt;/ANIM_NAME_KNOB&gt;
				&lt;ANIM_NAME_PUSH&gt;#ANIM_NAME_RIGHT_INNER_KNOB_PUSH#&lt;/ANIM_NAME_PUSH&gt;
				&lt;PART_ID&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/PART_ID&gt;
				&lt;CLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Inc)&lt;/CLOCKWISE_CODE&gt;
				&lt;ANTICLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Dec)&lt;/ANTICLOCKWISE_CODE&gt;
				&lt;LEFT_SINGLE_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#_Push)&lt;/LEFT_SINGLE_CODE&gt;
				&lt;LEFT_LEAVE_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#_Release)&lt;/LEFT_LEAVE_CODE&gt;
				&lt;TIMER_EVENTS_HANDLED_EXTERNALLY&gt;True&lt;/TIMER_EVENTS_HANDLED_EXTERNALLY&gt;
				&lt;LOCKABLE_EVENT_SECONDARY&gt;LeftRelease&lt;/LOCKABLE_EVENT_SECONDARY&gt;
				&lt;NO_LOCK_EVENT_SECONDARY&gt;RightRelease&lt;/NO_LOCK_EVENT_SECONDARY&gt;
				&lt;MOUSEFLAGS_DRAG_IM&gt;RightAll+LeftAll+Wheel+Lock+Unlock&lt;/MOUSEFLAGS_DRAG_IM&gt;
				&lt;WWISE_EVENT&gt;#WWISE_EVENT_SMALL_KNOB#&lt;/WWISE_EVENT&gt;
				&lt;WWISE_EVENT_1&gt;#WWISE_EVENT_PUSH_1#&lt;/WWISE_EVENT_1&gt;
				&lt;WWISE_EVENT_2&gt;#WWISE_EVENT_PUSH_2#&lt;/WWISE_EVENT_2&gt;
				&lt;THRESHOLD_X_INPUT&gt;0.05&lt;/THRESHOLD_X_INPUT&gt;
				&lt;THRESHOLD_X_MOUSE&gt;0.001&lt;/THRESHOLD_X_MOUSE&gt;
			&lt;/UseTemplate&gt;
		&lt;/Component&gt;
		&lt;UseTemplate Name=&quot;ASOBO_GT_Interaction_Tooltip&quot;&gt;
			&lt;NODE_ID&gt;#NODE_ID_RIGHT_OUTER_KNOB#&lt;/NODE_ID&gt;
		&lt;/UseTemplate&gt;
		&lt;Component ID=&quot;#NODE_ID_MIDDLE_KNOB#&quot; Node=&quot;#NODE_ID_MIDDLE_KNOB#&quot;&gt;
			&lt;Parameters Type=&quot;Override&quot;&gt;
				&lt;KNOB_ID&gt;Middle_Knob&lt;/KNOB_ID&gt;
				&lt;BTN_ID_EXTERNAL&gt;Middle_Knob_Button&lt;/BTN_ID_EXTERNAL&gt;
			&lt;/Parameters&gt;
			&lt;Parameters Type=&quot;Override&quot;&gt;
				&lt;TOOLTIP_TITLE&gt;@TT_Package.AS570_MIDDLE_KNOB_TITLE&lt;/TOOLTIP_TITLE&gt;
				&lt;TOOLTIP_ENTRY_0&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/TOOLTIP_ENTRY_0&gt;
			&lt;/Parameters&gt;
			&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
				&lt;BTN_ID&gt;#BTN_ID_EXTERNAL#&lt;/BTN_ID&gt;
				&lt;ANIM&gt;HOLD&lt;/ANIM&gt;
				&lt;ANIM_VAR&gt;_PushAnimVar&lt;/ANIM_VAR&gt;
				&lt;TT_INTERACTION&gt;PRIMARY_DOWN+SECONDARY_DOWN&lt;/TT_INTERACTION&gt;
				&lt;TT_INTERACTION_LOCKABLE&gt;PRIMARY_DOWN&lt;/TT_INTERACTION_LOCKABLE&gt;
				&lt;BINDING_INC_0&gt;Push&lt;/BINDING_INC_0&gt;
				&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
				&lt;SET_STATE_EXTERNAL&gt;p0 if{ (&amp;gt;H:#KEY_PREFIX#_MiddleKnob_Push) }&lt;/SET_STATE_EXTERNAL&gt;
			&lt;/UseInputEvent&gt;
			&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
				&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_MiddleKnob_INC) } els{ (&amp;gt;H:#KEY_PREFIX#_MiddleKnob_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS570_MIDDLE_KNOB_ACTION&lt;/TT_DESCRIPTION_ID&gt;
			&lt;/UseInputEvent&gt;
			&lt;UseTemplate Name=&quot;ASOBO_GT_Knob_Infinite_Push&quot;&gt;
				&lt;ANIM_NAME_KNOB&gt;#ANIM_NAME_MIDDLE_KNOB#&lt;/ANIM_NAME_KNOB&gt;
				&lt;ANIM_NAME_PUSH&gt;#ANIM_NAME_MIDDLE_KNOB_PUSH#&lt;/ANIM_NAME_PUSH&gt;
				&lt;PART_ID&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/PART_ID&gt;
				&lt;CLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Inc)&lt;/CLOCKWISE_CODE&gt;
				&lt;ANTICLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Dec)&lt;/ANTICLOCKWISE_CODE&gt;
				&lt;LEFT_SINGLE_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#_Push)&lt;/LEFT_SINGLE_CODE&gt;
				&lt;WWISE_EVENT&gt;#WWISE_EVENT_SMALL_KNOB#&lt;/WWISE_EVENT&gt;
				&lt;WWISE_EVENT_1&gt;#WWISE_EVENT_PUSH_1#&lt;/WWISE_EVENT_1&gt;
				&lt;WWISE_EVENT_2&gt;#WWISE_EVENT_PUSH_2#&lt;/WWISE_EVENT_2&gt;
				&lt;THRESHOLD_MOUSE&gt;0.01&lt;/THRESHOLD_MOUSE&gt;
				&lt;THRESHOLD_INPUT&gt;0.0005&lt;/THRESHOLD_INPUT&gt;
			&lt;/UseTemplate&gt;
		&lt;/Component&gt;
		&lt;Condition NotEmpty=&quot;NODE_ID_MIDDLE_KNOB_BACKLIGHT&quot;&gt;
			&lt;Component ID=&quot;#NODE_ID_MIDDLE_KNOB_BACKLIGHT#&quot; Node=&quot;#NODE_ID_MIDDLE_KNOB_BACKLIGHT#&quot;&gt;
				&lt;UseTemplate Name=&quot;ASOBO_GT_Emissive_Gauge&quot;&gt;
					&lt;EMISSIVE_CODE&gt;#KNOB_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
				&lt;/UseTemplate&gt;
			&lt;/Component&gt;
		&lt;/Condition&gt;
		&lt;UseTemplate Name=&quot;WT_G3000_GTC_Joystick_Template&quot;&gt;
			&lt;NODE_ID&gt;#NODE_ID_LEFT_JOYSTICK#&lt;/NODE_ID&gt;
			&lt;PAN_NODE_ID&gt;#PAN_NODE_ID_LEFT_JOYSTICK#&lt;/PAN_NODE_ID&gt;
			&lt;ANIM_NAME_L_R&gt;#ANIM_NAME_LEFT_JOYSTICK_L_R#&lt;/ANIM_NAME_L_R&gt;
			&lt;ANIM_NAME_DN_UP&gt;#ANIM_NAME_LEFT_JOYSTICK_DN_UP#&lt;/ANIM_NAME_DN_UP&gt;
			&lt;ANIM_NAME_KNOB&gt;#ANIM_NAME_LEFT_JOYSTICK_KNOB#&lt;/ANIM_NAME_KNOB&gt;
			&lt;ANIM_NAME_PUSH&gt;#ANIM_NAME_LEFT_JOYSTICK_PUSH#&lt;/ANIM_NAME_PUSH&gt;
			&lt;Condition Valid=&quot;LEFT_JOYSTICK_INVERT_ANIM_L_R&quot;&gt;
				&lt;INVERT_ANIM_L_R&gt;True&lt;/INVERT_ANIM_L_R&gt;
			&lt;/Condition&gt;
			&lt;Condition Valid=&quot;LEFT_JOYSTICK_INVERT_ANIM_DN_UP&quot;&gt;
				&lt;INVERT_ANIM_DN_UP&gt;True&lt;/INVERT_ANIM_DN_UP&gt;
			&lt;/Condition&gt;
			&lt;THRESHOLD_X_INPUT&gt;#JOYSTICK_THRESHOLD_X_INPUT#&lt;/THRESHOLD_X_INPUT&gt;
			&lt;THRESHOLD_X_MOUSE&gt;#JOYSTICK_THRESHOLD_X_MOUSE#&lt;/THRESHOLD_X_MOUSE&gt;
			&lt;THRESHOLD_Y_INPUT&gt;#JOYSTICK_THRESHOLD_Y_INPUT#&lt;/THRESHOLD_Y_INPUT&gt;
			&lt;THRESHOLD_Y_MOUSE&gt;#JOYSTICK_THRESHOLD_Y_MOUSE#&lt;/THRESHOLD_Y_MOUSE&gt;
		&lt;/UseTemplate&gt;
		&lt;Condition NotEmpty=&quot;NODE_ID_LEFT_JOYSTICK_BACKLIGHT&quot;&gt;
			&lt;Component ID=&quot;#NODE_ID_LEFT_JOYSTICK_BACKLIGHT#&quot; Node=&quot;#NODE_ID_LEFT_JOYSTICK_BACKLIGHT#&quot;&gt;
				&lt;UseTemplate Name=&quot;ASOBO_GT_Emissive_Gauge&quot;&gt;
					&lt;EMISSIVE_CODE&gt;#KNOB_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
				&lt;/UseTemplate&gt;
			&lt;/Component&gt;
		&lt;/Condition&gt;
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
								<li>AS3000</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>SCREEN_NODE_ID (using AS3000, SUFFIX_ID)</li>
								<li>INPUT_EVENT_ID_SOURCE (using SUFFIX_ID)</li>
								<li>KEY_PREFIX (using ID)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersOverride">Override</span>
						<div>
							<p class="mb_params">ParametersFn used:</p>
							<ul>
								<li>
									<a href="#g3000_gtc_backlight_var">G3000_GTC_Backlight_Var</a>
								</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>EMISSIVE_MIN</li>
								<li>EMISSIVE_MAX</li>
								<li>EMISSIVE_GAMMA</li>
								<li>EMISSIVE_INPUT (using BACKLIGHT_VAR_TYPE, BACKLIGHT_VAR_NAME)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>SCREEN_EMISSIVE_MIN (using EMISSIVE_MIN)</li>
								<li>SCREEN_EMISSIVE_MAX (using EMISSIVE_MAX)</li>
								<li>SCREEN_EMISSIVE_GAMMA (using EMISSIVE_GAMMA)</li>
								<li>SCREEN_EMISSIVE_INPUT (using EMISSIVE_INPUT)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>KNOB_EMISSIVE_MIN (using EMISSIVE_MIN)</li>
								<li>KNOB_EMISSIVE_MAX (using EMISSIVE_MAX)</li>
								<li>KNOB_EMISSIVE_GAMMA (using EMISSIVE_GAMMA)</li>
								<li>KNOB_EMISSIVE_INPUT (using EMISSIVE_INPUT)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">ParametersFn used:</p>
							<ul>
								<li>
									<a href="../common/#g3000_emissive_power_curve">G3000_Emissive_Power_Curve</a>
									<div>
										<p class="mb_params">Parameters set:</p>
										<ul>
											<li>PREFIX</li>
										</ul>
									</div>
								</li>
								<li>
									<a href="../common/#g3000_emissive_power_curve">G3000_Emissive_Power_Curve</a>
									<div>
										<p class="mb_params">Parameters set:</p>
										<ul>
											<li>PREFIX</li>
										</ul>
									</div>
								</li>
							</ul>
						</div>
					</li>
				</ul>
				<div>
					<p class="mb_params">Parameters read:</p>
					<ul>
						<li>ID</li>
					</ul>
					<p class="mb_params">Components:</p>
					<ul>
						<li>
							<span>AS580_Knobs_#ID#</span>
							<div>
								<p class="mb_params">Parameters read:</p>
								<ul>
									<li>NODE_ID_RIGHT_OUTER_KNOB</li>
									<li>NODE_ID_RIGHT_INNER_KNOB</li>
									<li>NODE_ID_MIDDLE_KNOB</li>
								</ul>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>WWISE_EVENT_LARGE_KNOB</li>
									<li>WWISE_EVENT_SMALL_KNOB</li>
									<li>WWISE_EVENT_PUSH_1</li>
									<li>WWISE_EVENT_PUSH_2</li>
									<li>COUNT</li>
									<li>NODE_ID_RIGHT_OUTER_KNOB (using SUFFIX_ID)</li>
									<li>ANIM_NAME_RIGHT_OUTER_KNOB (using SUFFIX_ID)</li>
									<li>NODE_ID_RIGHT_INNER_KNOB (using SUFFIX_ID)</li>
									<li>ANIM_NAME_RIGHT_INNER_KNOB (using SUFFIX_ID)</li>
									<li>ANIM_NAME_RIGHT_INNER_KNOB_PUSH (using SUFFIX_ID)</li>
									<li>NODE_ID_LEFT_JOYSTICK (using SUFFIX_ID)</li>
									<li>PAN_NODE_ID_LEFT_JOYSTICK (using SUFFIX_ID)</li>
									<li>ANIM_NAME_LEFT_JOYSTICK_KNOB (using SUFFIX_ID)</li>
									<li>ANIM_NAME_LEFT_JOYSTICK_PUSH (using SUFFIX_ID)</li>
									<li>ANIM_NAME_LEFT_JOYSTICK_L_R (using SUFFIX_ID)</li>
									<li>ANIM_NAME_LEFT_JOYSTICK_DN_UP (using SUFFIX_ID)</li>
									<li>NODE_ID_MIDDLE_KNOB (using SUFFIX_ID)</li>
									<li>ANIM_NAME_MIDDLE_KNOB (using SUFFIX_ID)</li>
									<li>ANIM_NAME_MIDDLE_KNOB_PUSH (using SUFFIX_ID)</li>
									<li>LONG_CLICK_TIME</li>
									<li>JOYSTICK_THRESHOLD_X_INPUT</li>
									<li>JOYSTICK_THRESHOLD_X_MOUSE</li>
									<li>JOYSTICK_THRESHOLD_Y_INPUT</li>
									<li>JOYSTICK_THRESHOLD_Y_MOUSE</li>
								</ul>
								<p class="mb_params">Components:</p>
								<ul>
									<li>
										<span>#NODE_ID_RIGHT_OUTER_KNOB# (Node: #NODE_ID_RIGHT_OUTER_KNOB#)</span>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>KNOB_ID</li>
												<li>TOOLTIP_TITLE</li>
												<li>TOOLTIP_ENTRY_0 (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
												<li>SET_STATE_EXTERNAL (using KEY_PREFIX)</li>
												<li>TT_DESCRIPTION_ID</li>
											</ul>
											<p> </p>
<p class="mb_params">Templates used:</p>
											<ul>
												<li>
													<span>ASOBO_GT_Knob_Infinite</span>
													<div>
														<p class="mb_params">Parameters set:</p>
														<ul>
															<li>ANIM_NAME (using ANIM_NAME_RIGHT_OUTER_KNOB)</li>
															<li>PART_ID (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>CLOCKWISE_CODE (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>ANTICLOCKWISE_CODE (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>WWISE_EVENT (using WWISE_EVENT_LARGE_KNOB)</li>
															<li>THRESHOLD_INPUT</li>
															<li>THRESHOLD_MOUSE</li>
														</ul>
													</div>
												</li>
											</ul>
										</div>
									</li>
									<li>
										<span>#NODE_ID_RIGHT_INNER_KNOB# (Node: #NODE_ID_RIGHT_INNER_KNOB#)</span>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>KNOB_ID</li>
												<li>BTN_ID_EXTERNAL</li>
												<li>TOOLTIP_TITLE</li>
												<li>TOOLTIP_ENTRY_0 (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
												<li>TOOLTIP_ENTRY_1 (using INPUT_EVENT_ID_SOURCE, BTN_ID_EXTERNAL)</li>
												<li>TT_INTERACTION</li>
												<li>TT_INTERACTION_LOCKABLE</li>
												<li>BTN_ID (using BTN_ID_EXTERNAL)</li>
												<li>SET_ARG_COUNT</li>
												<li>SET_STATE_EXTERNAL (using LONG_CLICK_TIME, KEY_PREFIX)</li>
												<li>ANIM</li>
												<li>BINDING_INC_0</li>
												<li>BINDING_INC_0_PARAM_0</li>
												<li>BINDING_DEC_0</li>
												<li>BINDING_DEC_0_PARAM_0</li>
												<li>BINDING_SET_0</li>
												<li>BINDING_SET_0_PARAM_0</li>
												<li>BINDING_SET_0_PARAM_1 (using LONG_CLICK_TIME)</li>
												<li>TT_DESCRIPTION_ID</li>
												<li>SET_STATE_EXTERNAL (using KEY_PREFIX)</li>
											</ul>
											<p> </p>
<p class="mb_params">Templates used:</p>
											<ul>
												<li>
													<span>ASOBO_GT_Knob_Infinite_Push_Timed</span>
													<div>
														<p class="mb_params">Parameters set:</p>
														<ul>
															<li>CURSOR_LEFT</li>
															<li>CURSOR_RIGHT</li>
															<li>ANIM_NAME_KNOB (using ANIM_NAME_RIGHT_INNER_KNOB)</li>
															<li>ANIM_NAME_PUSH (using ANIM_NAME_RIGHT_INNER_KNOB_PUSH)</li>
															<li>PART_ID (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>CLOCKWISE_CODE (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>ANTICLOCKWISE_CODE (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>LEFT_SINGLE_CODE (using INPUT_EVENT_ID_SOURCE, BTN_ID_EXTERNAL)</li>
															<li>LEFT_LEAVE_CODE (using INPUT_EVENT_ID_SOURCE, BTN_ID_EXTERNAL)</li>
															<li>TIMER_EVENTS_HANDLED_EXTERNALLY</li>
															<li>LOCKABLE_EVENT_SECONDARY</li>
															<li>NO_LOCK_EVENT_SECONDARY</li>
															<li>MOUSEFLAGS_DRAG_IM</li>
															<li>WWISE_EVENT (using WWISE_EVENT_SMALL_KNOB)</li>
															<li>WWISE_EVENT_1 (using WWISE_EVENT_PUSH_1)</li>
															<li>WWISE_EVENT_2 (using WWISE_EVENT_PUSH_2)</li>
															<li>THRESHOLD_X_INPUT</li>
															<li>THRESHOLD_X_MOUSE</li>
														</ul>
													</div>
												</li>
											</ul>
										</div>
									</li>
									<li>
										<span>#NODE_ID_MIDDLE_KNOB# (Node: #NODE_ID_MIDDLE_KNOB#)</span>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>KNOB_ID</li>
												<li>BTN_ID_EXTERNAL</li>
												<li>TOOLTIP_TITLE</li>
												<li>TOOLTIP_ENTRY_0 (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
												<li>BTN_ID (using BTN_ID_EXTERNAL)</li>
												<li>ANIM</li>
												<li>ANIM_VAR</li>
												<li>TT_INTERACTION</li>
												<li>TT_INTERACTION_LOCKABLE</li>
												<li>BINDING_INC_0</li>
												<li>BINDING_INC_0_PARAM_0</li>
												<li>SET_STATE_EXTERNAL (using KEY_PREFIX)</li>
												<li>TT_DESCRIPTION_ID</li>
											</ul>
											<p> </p>
<p class="mb_params">Templates used:</p>
											<ul>
												<li>
													<span>ASOBO_GT_Knob_Infinite_Push</span>
													<div>
														<p class="mb_params">Parameters set:</p>
														<ul>
															<li>ANIM_NAME_KNOB (using ANIM_NAME_MIDDLE_KNOB)</li>
															<li>ANIM_NAME_PUSH (using ANIM_NAME_MIDDLE_KNOB_PUSH)</li>
															<li>PART_ID (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>CLOCKWISE_CODE (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>ANTICLOCKWISE_CODE (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>LEFT_SINGLE_CODE (using INPUT_EVENT_ID_SOURCE, BTN_ID_EXTERNAL)</li>
															<li>WWISE_EVENT (using WWISE_EVENT_SMALL_KNOB)</li>
															<li>WWISE_EVENT_1 (using WWISE_EVENT_PUSH_1)</li>
															<li>WWISE_EVENT_2 (using WWISE_EVENT_PUSH_2)</li>
															<li>THRESHOLD_MOUSE</li>
															<li>THRESHOLD_INPUT</li>
														</ul>
													</div>
												</li>
											</ul>
										</div>
									</li>
								</ul>
								<p> </p>
<p class="mb_params">Templates used:</p>
								<ul>
									<li>
										<span>ASOBO_GT_Interaction_Tooltip</span>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>NODE_ID (using NODE_ID_RIGHT_OUTER_KNOB)</li>
											</ul>
										</div>
									</li>
									<li>
										<a href="#wt_g3000_gtc_joystick_template">WT_G3000_GTC_Joystick_Template</a>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>NODE_ID (using NODE_ID_LEFT_JOYSTICK)</li>
												<li>PAN_NODE_ID (using PAN_NODE_ID_LEFT_JOYSTICK)</li>
												<li>ANIM_NAME_L_R (using ANIM_NAME_LEFT_JOYSTICK_L_R)</li>
												<li>ANIM_NAME_DN_UP (using ANIM_NAME_LEFT_JOYSTICK_DN_UP)</li>
												<li>ANIM_NAME_KNOB (using ANIM_NAME_LEFT_JOYSTICK_KNOB)</li>
												<li>ANIM_NAME_PUSH (using ANIM_NAME_LEFT_JOYSTICK_PUSH)</li>
												<li>THRESHOLD_X_INPUT (using JOYSTICK_THRESHOLD_X_INPUT)</li>
												<li>THRESHOLD_X_MOUSE (using JOYSTICK_THRESHOLD_X_MOUSE)</li>
												<li>THRESHOLD_Y_INPUT (using JOYSTICK_THRESHOLD_Y_INPUT)</li>
												<li>THRESHOLD_Y_MOUSE (using JOYSTICK_THRESHOLD_Y_MOUSE)</li>
											</ul>
											<p class="mb_params">Condition: Valid(LEFT_JOYSTICK_INVERT_ANIM_L_R)</p>
											<ul>
												
												<li>
													<div>
														<div class="collapsible">Case: True</div>
														<div class="collapsibleContent">
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>INVERT_ANIM_L_R</li>
															</ul>
														</div>
													</div>
												</li>
											</ul>
											<p class="mb_params">Condition: Valid(LEFT_JOYSTICK_INVERT_ANIM_DN_UP)</p>
											<ul>
												
												<li>
													<div>
														<div class="collapsible">Case: True</div>
														<div class="collapsibleContent">
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>INVERT_ANIM_DN_UP</li>
															</ul>
														</div>
													</div>
												</li>
											</ul>
										</div>
									</li>
								</ul>
								<p class="mb_params">Condition: Valid(NO_KNOB_BACKLIGHT)</p>
								<ul>
									
									<li>
										<div>
											<div class="collapsible">Case: False</div>
											<div class="collapsibleContent">
												<p class="mb_params">Parameters set:</p>
												<ul>
													<li>NODE_ID_RIGHT_OUTER_KNOB_BACKLIGHT (using SUFFIX_ID)</li>
													<li>NODE_ID_MIDDLE_KNOB_BACKLIGHT (using SUFFIX_ID)</li>
													<li>NODE_ID_LEFT_JOYSTICK_BACKLIGHT (using SUFFIX_ID)</li>
												</ul>
											</div>
										</div>
									</li>
								</ul>
								<p class="mb_params">Condition: NotEmpty(NODE_ID_RIGHT_OUTER_KNOB_BACKLIGHT)</p>
								<ul>
									
									<li>
										<div>
											<div class="collapsible">Case: True</div>
											<div class="collapsibleContent">
												<p class="mb_params">Parameters read:</p>
												<ul>
													<li>NODE_ID_RIGHT_OUTER_KNOB_BACKLIGHT</li>
												</ul>
												<p class="mb_params">Components:</p>
												<ul>
													<li>
														<span>#NODE_ID_RIGHT_OUTER_KNOB_BACKLIGHT# (Node: #NODE_ID_RIGHT_OUTER_KNOB_BACKLIGHT#)</span>
														<div>
															<p> </p>
<p class="mb_params">Templates used:</p>
															<ul>
																<li>
																	<span>ASOBO_GT_Emissive_Gauge</span>
																	<div>
																		<p class="mb_params">Parameters set:</p>
																		<ul>
																			<li>EMISSIVE_CODE (using KNOB_EMISSIVE_CODE)</li>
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
								<p class="mb_params">Condition: NotEmpty(NODE_ID_MIDDLE_KNOB_BACKLIGHT)</p>
								<ul>
									
									<li>
										<div>
											<div class="collapsible">Case: True</div>
											<div class="collapsibleContent">
												<p class="mb_params">Parameters read:</p>
												<ul>
													<li>NODE_ID_MIDDLE_KNOB_BACKLIGHT</li>
												</ul>
												<p class="mb_params">Components:</p>
												<ul>
													<li>
														<span>#NODE_ID_MIDDLE_KNOB_BACKLIGHT# (Node: #NODE_ID_MIDDLE_KNOB_BACKLIGHT#)</span>
														<div>
															<p> </p>
<p class="mb_params">Templates used:</p>
															<ul>
																<li>
																	<span>ASOBO_GT_Emissive_Gauge</span>
																	<div>
																		<p class="mb_params">Parameters set:</p>
																		<ul>
																			<li>EMISSIVE_CODE (using KNOB_EMISSIVE_CODE)</li>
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
								<p class="mb_params">Condition: NotEmpty(NODE_ID_LEFT_JOYSTICK_BACKLIGHT)</p>
								<ul>
									
									<li>
										<div>
											<div class="collapsible">Case: True</div>
											<div class="collapsibleContent">
												<p class="mb_params">Parameters read:</p>
												<ul>
													<li>NODE_ID_LEFT_JOYSTICK_BACKLIGHT</li>
												</ul>
												<p class="mb_params">Components:</p>
												<ul>
													<li>
														<span>#NODE_ID_LEFT_JOYSTICK_BACKLIGHT# (Node: #NODE_ID_LEFT_JOYSTICK_BACKLIGHT#)</span>
														<div>
															<p> </p>
<p class="mb_params">Templates used:</p>
															<ul>
																<li>
																	<span>ASOBO_GT_Emissive_Gauge</span>
																	<div>
																		<p class="mb_params">Parameters set:</p>
																		<ul>
																			<li>EMISSIVE_CODE (using KNOB_EMISSIVE_CODE)</li>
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
						</li>
					</ul>
					<p> </p>
<p class="mb_params">Templates used:</p>
					<ul>
						<li>
							<span>ASOBO_AS3000_TSC_Screen_Template</span>
							<div>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>NODE_ID (using SCREEN_NODE_ID)</li>
									<li>AS3000</li>
									<li>EMISSIVE_CODE (using SCREEN_EMISSIVE_CODE)</li>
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
				<h4 id="wt_g3000_gtc_joystick_template">WT_G3000_GTC_Joystick_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_GTC_Joystick_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;NODE_ID&gt;AS580_KNOB_02#SUFFIX_ID#&lt;/NODE_ID&gt;
		&lt;PAN_NODE_ID&gt;AS580_Joystick_Range_Pan#SUFFIX_ID#&lt;/PAN_NODE_ID&gt;
		&lt;ANIM_NAME_L_R&gt;AS580_Joystick_Range_L_R#SUFFIX_ID#&lt;/ANIM_NAME_L_R&gt;
		&lt;ANIM_NAME_DN_UP&gt;AS580_Joystick_Range_DN_UP#SUFFIX_ID#&lt;/ANIM_NAME_DN_UP&gt;
		&lt;ANIM_NAME_KNOB&gt;AS580_Knob_02#SUFFIX_ID#&lt;/ANIM_NAME_KNOB&gt;
		&lt;ANIM_NAME_PUSH&gt;AS580_Joystick_Range_Push#SUFFIX_ID#&lt;/ANIM_NAME_PUSH&gt;
		&lt;THRESHOLD_X_INPUT&gt;0.1&lt;/THRESHOLD_X_INPUT&gt;
		&lt;THRESHOLD_X_MOUSE&gt;0.01&lt;/THRESHOLD_X_MOUSE&gt;
		&lt;THRESHOLD_Y_INPUT&gt;0.1&lt;/THRESHOLD_Y_INPUT&gt;
		&lt;THRESHOLD_Y_MOUSE&gt;0.01&lt;/THRESHOLD_Y_MOUSE&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Override&quot;&gt;
		&lt;KNOB_X_ID&gt;Joystick_Range_Pan_X&lt;/KNOB_X_ID&gt;
		&lt;KNOB_Y_ID&gt;Joystick_Range_Pan_Y&lt;/KNOB_Y_ID&gt;
		&lt;KNOB_ZOOM_ID&gt;Joystick_Range_Zoom&lt;/KNOB_ZOOM_ID&gt;
		&lt;BTN_ID_CURSOR&gt;Joystick_Range_Cursor&lt;/BTN_ID_CURSOR&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Override&quot;&gt;
		&lt;JOYSTICK_X_CODE_LEFT&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_X_ID#_Left)&lt;/JOYSTICK_X_CODE_LEFT&gt;
		&lt;JOYSTICK_X_CODE_RIGHT&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_X_ID#_Right)&lt;/JOYSTICK_X_CODE_RIGHT&gt;
		&lt;JOYSTICK_Y_CODE_DOWN&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_Y_ID#_Down)&lt;/JOYSTICK_Y_CODE_DOWN&gt;
		&lt;JOYSTICK_Y_CODE_UP&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_Y_ID#_Up)&lt;/JOYSTICK_Y_CODE_UP&gt;
		&lt;WHEEL_UP_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ZOOM_ID#_Out)&lt;/WHEEL_UP_CODE&gt;
		&lt;WHEEL_DOWN_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ZOOM_ID#_In)&lt;/WHEEL_DOWN_CODE&gt;
		&lt;LEFT_SINGLE_CODE_DEFAULT_IM&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_CURSOR#_Push) &lt;/LEFT_SINGLE_CODE_DEFAULT_IM&gt;
	&lt;/Parameters&gt;
	&lt;Component ID=&quot;#NODE_ID#&quot; Node=&quot;#NODE_ID#&quot;&gt;
		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;TOOLTIP_TITLE&gt;@TT_Package.AS570_JOYSTICK_TITLE&lt;/TOOLTIP_TITLE&gt;
			&lt;TOOLTIP_ENTRY_0&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_X_ID#&lt;/TOOLTIP_ENTRY_0&gt;
			&lt;TOOLTIP_ENTRY_1&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_Y_ID#&lt;/TOOLTIP_ENTRY_1&gt;
			&lt;TOOLTIP_ENTRY_2&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ZOOM_ID#&lt;/TOOLTIP_ENTRY_2&gt;
			&lt;TOOLTIP_ENTRY_3&gt;#INPUT_EVENT_ID_SOURCE#_#BTN_ID_CURSOR#&lt;/TOOLTIP_ENTRY_3&gt;
		&lt;/Parameters&gt;
		&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
			&lt;KNOB_ID&gt;#KNOB_X_ID#&lt;/KNOB_ID&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS570_JOYSTICK_ACTION&lt;/TT_DESCRIPTION_ID&gt;
			&lt;TT_ICON&gt;MOVE_AXIS_X&lt;/TT_ICON&gt;
			&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_Joystick_Right) } els{ (&amp;gt;H:#KEY_PREFIX#_Joystick_Left) }&lt;/SET_STATE_EXTERNAL&gt;
			&lt;BINDING_INC_0&gt;Right&lt;/BINDING_INC_0&gt;
			&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
			&lt;BINDING_DEC_0&gt;Left&lt;/BINDING_DEC_0&gt;
			&lt;BINDING_DEC_0_PARAM_0&gt;1&lt;/BINDING_DEC_0_PARAM_0&gt;
			&lt;NO_ANIM_VAR_UPDATE&gt;True&lt;/NO_ANIM_VAR_UPDATE&gt;
		&lt;/UseInputEvent&gt;
		&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
			&lt;KNOB_ID&gt;#KNOB_Y_ID#&lt;/KNOB_ID&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS570_JOYSTICK_POINTER_ACTION&lt;/TT_DESCRIPTION_ID&gt;
			&lt;TT_ICON&gt;MOVE_AXIS_Y&lt;/TT_ICON&gt;
			&lt;TT_INTERACTION&gt;PRIMARY_DOWN+Y_AXIS&lt;/TT_INTERACTION&gt;
			&lt;TT_INTERACTION_LOCKABLE&gt;Y_AXIS&lt;/TT_INTERACTION_LOCKABLE&gt;
			&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_Joystick_Up) } els{ (&amp;gt;H:#KEY_PREFIX#_Joystick_Down) }&lt;/SET_STATE_EXTERNAL&gt;
			&lt;BINDING_INC_0&gt;Up&lt;/BINDING_INC_0&gt;
			&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
			&lt;BINDING_DEC_0&gt;Down&lt;/BINDING_DEC_0&gt;
			&lt;BINDING_DEC_0_PARAM_0&gt;1&lt;/BINDING_DEC_0_PARAM_0&gt;
			&lt;NO_ANIM_VAR_UPDATE&gt;True&lt;/NO_ANIM_VAR_UPDATE&gt;
		&lt;/UseInputEvent&gt;
		&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
			&lt;KNOB_ID&gt;#KNOB_ZOOM_ID#&lt;/KNOB_ID&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS1000_PFD_JOYSTICK_RANGE_KNOB_ACTION&lt;/TT_DESCRIPTION_ID&gt;
			&lt;TT_INTERACTION&gt;PRIMARY_DOWN+INCREASE+DECREASE&lt;/TT_INTERACTION&gt;
			&lt;TT_INTERACTION_LOCKABLE&gt;INCREASE+DECREASE&lt;/TT_INTERACTION_LOCKABLE&gt;
			&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_Joystick_INC) } els{ (&amp;gt;H:#KEY_PREFIX#_Joystick_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
			&lt;BINDING_INC_0&gt;Out&lt;/BINDING_INC_0&gt;
			&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
			&lt;BINDING_DEC_0&gt;In&lt;/BINDING_DEC_0&gt;
			&lt;BINDING_DEC_0_PARAM_0&gt;1&lt;/BINDING_DEC_0_PARAM_0&gt;
		&lt;/UseInputEvent&gt;
		&lt;UseTemplate Name=&quot;ASOBO_AS1000_Push_Event_Only_Template&quot;&gt;
			&lt;BTN_ID&gt;#BTN_ID_CURSOR#&lt;/BTN_ID&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS580_LOWER_KNOB_ACTION_PUSH&lt;/TT_DESCRIPTION_ID&gt;
			&lt;SET_STATE_EXTERNAL&gt;(&amp;gt;H:#KEY_PREFIX#_Joystick_Push)&lt;/SET_STATE_EXTERNAL&gt;
		&lt;/UseTemplate&gt;
		&lt;UseTemplate Name=&quot;ASOBO_GT_Joystick_Interaction_Knob&quot;&gt;
			&lt;ID&gt;#INPUT_EVENT_ID_SOURCE#_Joystick&lt;/ID&gt;
			&lt;UPDATE_FREQUENCY&gt;20&lt;/UPDATE_FREQUENCY&gt;
			&lt;ADDITIONAL_EVENT_HANDLING&gt;(M:Event) &amp;apos;LeftSingle&amp;apos; &amp;apos;RightSingle&amp;apos; (M:InputType) 1 == ? scmi 0 == if{ (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_CURSOR#_Push) quit }&lt;/ADDITIONAL_EVENT_HANDLING&gt;
			&lt;MOUSEFLAGS_DRAG_IM&gt;RightSingle+LeftAll+Wheel+Lock+Unlock&lt;/MOUSEFLAGS_DRAG_IM&gt;
			&lt;COUNT&gt;18&lt;/COUNT&gt;
			&lt;WWISE_EVENT_1&gt;as3000_knob_push_button_on&lt;/WWISE_EVENT_1&gt;
			&lt;WWISE_EVENT_2&gt;as3000_knob_push_button_off&lt;/WWISE_EVENT_2&gt;
			&lt;WWISE_EVENT&gt;as3000_knob_turn&lt;/WWISE_EVENT&gt;
			&lt;WWISE_JOYSTICK_EVENT_L&gt;as3000_joystick&lt;/WWISE_JOYSTICK_EVENT_L&gt;
			&lt;WWISE_JOYSTICK_EVENT_R&gt;as3000_joystick&lt;/WWISE_JOYSTICK_EVENT_R&gt;
			&lt;WWISE_JOYSTICK_EVENT_UP&gt;as3000_joystick&lt;/WWISE_JOYSTICK_EVENT_UP&gt;
			&lt;WWISE_JOYSTICK_EVENT_DN&gt;as3000_joystick&lt;/WWISE_JOYSTICK_EVENT_DN&gt;
		&lt;/UseTemplate&gt;
	&lt;/Component&gt;
	&lt;Component ID=&quot;#PAN_NODE_ID#&quot; Node=&quot;#PAN_NODE_ID#&quot;&gt;
		&lt;UseTemplate Name=&quot;ASOBO_GT_Joystick_Interaction_Pan&quot;&gt;
			&lt;WWISE_JOYSTICK_EVENT_L&gt;as3000_joystick&lt;/WWISE_JOYSTICK_EVENT_L&gt;
			&lt;WWISE_JOYSTICK_EVENT_R&gt;as3000_joystick&lt;/WWISE_JOYSTICK_EVENT_R&gt;
			&lt;WWISE_JOYSTICK_EVENT_UP&gt;as3000_joystick&lt;/WWISE_JOYSTICK_EVENT_UP&gt;
			&lt;WWISE_JOYSTICK_EVENT_DN&gt;as3000_joystick&lt;/WWISE_JOYSTICK_EVENT_DN&gt;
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
								<li>NODE_ID (using SUFFIX_ID)</li>
								<li>PAN_NODE_ID (using SUFFIX_ID)</li>
								<li>ANIM_NAME_L_R (using SUFFIX_ID)</li>
								<li>ANIM_NAME_DN_UP (using SUFFIX_ID)</li>
								<li>ANIM_NAME_KNOB (using SUFFIX_ID)</li>
								<li>ANIM_NAME_PUSH (using SUFFIX_ID)</li>
								<li>THRESHOLD_X_INPUT</li>
								<li>THRESHOLD_X_MOUSE</li>
								<li>THRESHOLD_Y_INPUT</li>
								<li>THRESHOLD_Y_MOUSE</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersOverride">Override</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>KNOB_X_ID</li>
								<li>KNOB_Y_ID</li>
								<li>KNOB_ZOOM_ID</li>
								<li>BTN_ID_CURSOR</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersOverride">Override</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>JOYSTICK_X_CODE_LEFT (using INPUT_EVENT_ID_SOURCE, KNOB_X_ID)</li>
								<li>JOYSTICK_X_CODE_RIGHT (using INPUT_EVENT_ID_SOURCE, KNOB_X_ID)</li>
								<li>JOYSTICK_Y_CODE_DOWN (using INPUT_EVENT_ID_SOURCE, KNOB_Y_ID)</li>
								<li>JOYSTICK_Y_CODE_UP (using INPUT_EVENT_ID_SOURCE, KNOB_Y_ID)</li>
								<li>WHEEL_UP_CODE (using INPUT_EVENT_ID_SOURCE, KNOB_ZOOM_ID)</li>
								<li>WHEEL_DOWN_CODE (using INPUT_EVENT_ID_SOURCE, KNOB_ZOOM_ID)</li>
								<li>LEFT_SINGLE_CODE_DEFAULT_IM (using INPUT_EVENT_ID_SOURCE, BTN_ID_CURSOR)</li>
							</ul>
						</div>
					</li>
				</ul>
				<div>
					<p class="mb_params">Parameters read:</p>
					<ul>
						<li>NODE_ID</li>
						<li>PAN_NODE_ID</li>
					</ul>
					<p class="mb_params">Components:</p>
					<ul>
						<li>
							<span>#NODE_ID# (Node: #NODE_ID#)</span>
							<div>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>TOOLTIP_TITLE</li>
									<li>TOOLTIP_ENTRY_0 (using INPUT_EVENT_ID_SOURCE, KNOB_X_ID)</li>
									<li>TOOLTIP_ENTRY_1 (using INPUT_EVENT_ID_SOURCE, KNOB_Y_ID)</li>
									<li>TOOLTIP_ENTRY_2 (using INPUT_EVENT_ID_SOURCE, KNOB_ZOOM_ID)</li>
									<li>TOOLTIP_ENTRY_3 (using INPUT_EVENT_ID_SOURCE, BTN_ID_CURSOR)</li>
									<li>KNOB_ID (using KNOB_X_ID)</li>
									<li>TT_DESCRIPTION_ID</li>
									<li>TT_ICON</li>
									<li>SET_STATE_EXTERNAL (using KEY_PREFIX)</li>
									<li>BINDING_INC_0</li>
									<li>BINDING_INC_0_PARAM_0</li>
									<li>BINDING_DEC_0</li>
									<li>BINDING_DEC_0_PARAM_0</li>
									<li>NO_ANIM_VAR_UPDATE</li>
									<li>KNOB_ID (using KNOB_Y_ID)</li>
									<li>TT_INTERACTION</li>
									<li>TT_INTERACTION_LOCKABLE</li>
									<li>KNOB_ID (using KNOB_ZOOM_ID)</li>
								</ul>
								<p> </p>
<p class="mb_params">Templates used:</p>
								<ul>
									<li>
										<span>ASOBO_AS1000_Push_Event_Only_Template</span>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>BTN_ID (using BTN_ID_CURSOR)</li>
												<li>TT_DESCRIPTION_ID</li>
												<li>SET_STATE_EXTERNAL (using KEY_PREFIX)</li>
											</ul>
										</div>
									</li>
									<li>
										<span>ASOBO_GT_Joystick_Interaction_Knob</span>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>ID (using INPUT_EVENT_ID_SOURCE)</li>
												<li>UPDATE_FREQUENCY</li>
												<li>ADDITIONAL_EVENT_HANDLING (using INPUT_EVENT_ID_SOURCE, BTN_ID_CURSOR)</li>
												<li>MOUSEFLAGS_DRAG_IM</li>
												<li>COUNT</li>
												<li>WWISE_EVENT_1</li>
												<li>WWISE_EVENT_2</li>
												<li>WWISE_EVENT</li>
												<li>WWISE_JOYSTICK_EVENT_L</li>
												<li>WWISE_JOYSTICK_EVENT_R</li>
												<li>WWISE_JOYSTICK_EVENT_UP</li>
												<li>WWISE_JOYSTICK_EVENT_DN</li>
											</ul>
										</div>
									</li>
								</ul>
							</div>
						</li>
						<li>
							<span>#PAN_NODE_ID# (Node: #PAN_NODE_ID#)</span>
							<div>
								<p> </p>
<p class="mb_params">Templates used:</p>
								<ul>
									<li>
										<span>ASOBO_GT_Joystick_Interaction_Pan</span>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>WWISE_JOYSTICK_EVENT_L</li>
												<li>WWISE_JOYSTICK_EVENT_R</li>
												<li>WWISE_JOYSTICK_EVENT_UP</li>
												<li>WWISE_JOYSTICK_EVENT_DN</li>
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
				<h4 id="wt_g3000_gtc_horizontal_subtemplate">WT_G3000_GTC_Horizontal_SubTemplate</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_GTC_Horizontal_SubTemplate&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;AS3000&gt;AS580&lt;/AS3000&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;FAILURE&gt;(A:CIRCUIT AVIONICS ON, Bool)&lt;/FAILURE&gt;
		&lt;ANIM_NEVER_FAILS&gt;True&lt;/ANIM_NEVER_FAILS&gt;
		&lt;INPUT_EVENT_ID_SOURCE&gt;AS3000_TSC_#ID#&lt;/INPUT_EVENT_ID_SOURCE&gt;
		&lt;SCREEN_NODE_ID&gt;AS3000_TSC_#ID#&lt;/SCREEN_NODE_ID&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Override&quot;&gt;
		&lt;UseParametersFn Name=&quot;G3000_GTC_Backlight_Var&quot;/&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;EMISSIVE_MIN&gt;0.02&lt;/EMISSIVE_MIN&gt;
		&lt;EMISSIVE_MAX&gt;1&lt;/EMISSIVE_MAX&gt;
		&lt;EMISSIVE_GAMMA&gt;2.2&lt;/EMISSIVE_GAMMA&gt;
		&lt;EMISSIVE_INPUT&gt;(#BACKLIGHT_VAR_TYPE#:#BACKLIGHT_VAR_NAME#)&lt;/EMISSIVE_INPUT&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;SCREEN_EMISSIVE_MIN&gt;#EMISSIVE_MIN#&lt;/SCREEN_EMISSIVE_MIN&gt;
		&lt;SCREEN_EMISSIVE_MAX&gt;#EMISSIVE_MAX#&lt;/SCREEN_EMISSIVE_MAX&gt;
		&lt;SCREEN_EMISSIVE_GAMMA&gt;#EMISSIVE_GAMMA#&lt;/SCREEN_EMISSIVE_GAMMA&gt;
		&lt;SCREEN_EMISSIVE_INPUT&gt;#EMISSIVE_INPUT#&lt;/SCREEN_EMISSIVE_INPUT&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;KNOB_EMISSIVE_MIN&gt;#EMISSIVE_MIN#&lt;/KNOB_EMISSIVE_MIN&gt;
		&lt;KNOB_EMISSIVE_MAX&gt;#EMISSIVE_MAX#&lt;/KNOB_EMISSIVE_MAX&gt;
		&lt;KNOB_EMISSIVE_GAMMA&gt;#EMISSIVE_GAMMA#&lt;/KNOB_EMISSIVE_GAMMA&gt;
		&lt;KNOB_EMISSIVE_INPUT&gt;#EMISSIVE_INPUT#&lt;/KNOB_EMISSIVE_INPUT&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;KEY_EMISSIVE_MIN&gt;#EMISSIVE_MIN#&lt;/KEY_EMISSIVE_MIN&gt;
		&lt;KEY_EMISSIVE_MAX&gt;#EMISSIVE_MAX#&lt;/KEY_EMISSIVE_MAX&gt;
		&lt;KEY_EMISSIVE_GAMMA&gt;#EMISSIVE_GAMMA#&lt;/KEY_EMISSIVE_GAMMA&gt;
		&lt;KEY_EMISSIVE_INPUT&gt;#EMISSIVE_INPUT#&lt;/KEY_EMISSIVE_INPUT&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;UseParametersFn Name=&quot;G3000_Emissive_Power_Curve&quot;&gt;
			&lt;PREFIX&gt;SCREEN&lt;/PREFIX&gt;
		&lt;/UseParametersFn&gt;
		&lt;UseParametersFn Name=&quot;G3000_Emissive_Power_Curve&quot;&gt;
			&lt;PREFIX&gt;KNOB&lt;/PREFIX&gt;
		&lt;/UseParametersFn&gt;
		&lt;UseParametersFn Name=&quot;G3000_Emissive_Power_Curve&quot;&gt;
			&lt;PREFIX&gt;KEY&lt;/PREFIX&gt;
		&lt;/UseParametersFn&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Override&quot;&gt;
		&lt;TOOLTIP_TITLE_SOFTKEY_1&gt;@TT_Package.AS580_PUSH_SOFTKEY_TITLE_PFD&lt;/TOOLTIP_TITLE_SOFTKEY_1&gt;
		&lt;TT_DESCRIPTION_ID_SOFTKEY_1&gt;@TT_Package.AS580_PUSH_SOFTKEY_ACTION_PFD&lt;/TT_DESCRIPTION_ID_SOFTKEY_1&gt;
		&lt;TOOLTIP_TITLE_SOFTKEY_2&gt;@TT_Package.AS580_PUSH_SOFTKEY_TITLE_MFD&lt;/TOOLTIP_TITLE_SOFTKEY_2&gt;
		&lt;TT_DESCRIPTION_ID_SOFTKEY_2&gt;@TT_Package.AS580_PUSH_SOFTKEY_ACTION_MFD&lt;/TT_DESCRIPTION_ID_SOFTKEY_2&gt;
		&lt;TOOLTIP_TITLE_SOFTKEY_3&gt;@TT_Package.AS580_PUSH_SOFTKEY_TITLE_NAV_COM&lt;/TOOLTIP_TITLE_SOFTKEY_3&gt;
		&lt;TT_DESCRIPTION_ID_SOFTKEY_3&gt;@TT_Package.AS580_PUSH_SOFTKEY_ACTION_NAV_COM&lt;/TT_DESCRIPTION_ID_SOFTKEY_3&gt;
	&lt;/Parameters&gt;
	&lt;UseTemplate Name=&quot;ASOBO_AS3000_TSC_Screen_Template&quot;&gt;
		&lt;NODE_ID&gt;#SCREEN_NODE_ID#&lt;/NODE_ID&gt;
		&lt;AS3000&gt;AS3000&lt;/AS3000&gt;
		&lt;USE_STATIC_SCREEN_EMISSIVE&gt;True&lt;/USE_STATIC_SCREEN_EMISSIVE&gt;
		&lt;EMISSIVE_CODE&gt;#SCREEN_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
	&lt;/UseTemplate&gt;
	&lt;Loop&gt;
		&lt;Setup&gt;
			&lt;Param&gt;KEY_ID&lt;/Param&gt;
			&lt;From&gt;1&lt;/From&gt;
			&lt;Inc&gt;1&lt;/Inc&gt;
			&lt;To&gt;3&lt;/To&gt;
		&lt;/Setup&gt;
		&lt;Do&gt;
			&lt;UseTemplate Name=&quot;ASOBO_AS3000_Softkey_Template&quot;&gt;
				&lt;NODE_ID&gt;AS580_Push_0#KEY_ID#_#DISPLAY_POS##SUFFIX_ID#&lt;/NODE_ID&gt;
				&lt;ANIM_NAME&gt;AS580_Push_0#KEY_ID#_#DISPLAY_POS##SUFFIX_ID#&lt;/ANIM_NAME&gt;
				&lt;PART_ID&gt;AS580_Push_0#KEY_ID#_#DISPLAY_POS#&lt;/PART_ID&gt;
				&lt;HTML_KEY&gt;AS3000_TSC_Horizontal_#ID#_SoftKey_#KEY_ID#&lt;/HTML_KEY&gt;
				&lt;BTN_ID&gt;Softkey_#KEY_ID#&lt;/BTN_ID&gt;
				&lt;EMISSIVE_CODE&gt;#KEY_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
				&lt;TOOLTIP_TITLE_SOFTKEY Process=&quot;Param&quot;&gt;TOOLTIP_TITLE_SOFTKEY_#KEY_ID#&lt;/TOOLTIP_TITLE_SOFTKEY&gt;
				&lt;TT_DESCRIPTION_ID_SOFTKEY Process=&quot;Param&quot;&gt;TT_DESCRIPTION_ID_SOFTKEY_#KEY_ID#&lt;/TT_DESCRIPTION_ID_SOFTKEY&gt;
				&lt;TT_DESCRIPTION_INDEX/&gt;
			&lt;/UseTemplate&gt;
		&lt;/Do&gt;
	&lt;/Loop&gt;
	&lt;Component ID=&quot;AS580_Knobs_#ID#&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;WWISE_EVENT_LARGE_KNOB&gt;AS580_big_knob_turn&lt;/WWISE_EVENT_LARGE_KNOB&gt;
			&lt;WWISE_EVENT_SMALL_KNOB&gt;AS580_knob_turn&lt;/WWISE_EVENT_SMALL_KNOB&gt;
			&lt;WWISE_EVENT_PUSH_1&gt;AS580_knob_push_button_on&lt;/WWISE_EVENT_PUSH_1&gt;
			&lt;WWISE_EVENT_PUSH_2&gt;AS580_knob_push_button_off&lt;/WWISE_EVENT_PUSH_2&gt;
			&lt;COUNT&gt;36&lt;/COUNT&gt;
			&lt;NODE_ID_LARGE_KNOB&gt;AS580_KNOB_01_#DISPLAY_POS#&lt;/NODE_ID_LARGE_KNOB&gt;
			&lt;ANIM_NAME_LARGE_KNOB&gt;AS580_KNOB_01_#DISPLAY_POS#&lt;/ANIM_NAME_LARGE_KNOB&gt;
			&lt;NODE_ID_SMALL_KNOB&gt;AS580_KNOB_01_SMALL_#DISPLAY_POS#&lt;/NODE_ID_SMALL_KNOB&gt;
			&lt;ANIM_NAME_SMALL_KNOB&gt;AS580_KNOB_01_SMALL_#DISPLAY_POS#&lt;/ANIM_NAME_SMALL_KNOB&gt;
			&lt;ANIM_NAME_SMALL_KNOB_PUSH&gt;AS580_Push_KNOB_01_SMALL_#DISPLAY_POS#&lt;/ANIM_NAME_SMALL_KNOB_PUSH&gt;
			&lt;NODE_ID_LOWER_KNOB&gt;AS580_KNOB_02_#DISPLAY_POS#&lt;/NODE_ID_LOWER_KNOB&gt;
			&lt;ANIM_NAME_LOWER_KNOB&gt;AS580_KNOB_02_#DISPLAY_POS#&lt;/ANIM_NAME_LOWER_KNOB&gt;
			&lt;ANIM_NAME_LOWER_KNOB_PUSH&gt;AS580_Push_KNOB_02_#DISPLAY_POS#&lt;/ANIM_NAME_LOWER_KNOB_PUSH&gt;
			&lt;LONG_CLICK_TIME&gt;2&lt;/LONG_CLICK_TIME&gt;
			&lt;Condition Valid=&quot;NO_KNOB_BACKLIGHT&quot;&gt;
				&lt;False&gt;
					&lt;NODE_ID_LARGE_KNOB_BACKLIGHT&gt;AS580_KNOB_01_BACKLIGHT_#DISPLAY_POS#&lt;/NODE_ID_LARGE_KNOB_BACKLIGHT&gt;
					&lt;NODE_ID_LOWER_KNOB_BACKLIGHT&gt;AS580_KNOB_02_BACKLIGHT_#DISPLAY_POS#&lt;/NODE_ID_LOWER_KNOB_BACKLIGHT&gt;
				&lt;/False&gt;
			&lt;/Condition&gt;
		&lt;/Parameters&gt;
		&lt;Component ID=&quot;#NODE_ID_LARGE_KNOB#&quot; Node=&quot;#NODE_ID_LARGE_KNOB#&quot;&gt;
			&lt;Parameters Type=&quot;Override&quot;&gt;
				&lt;KNOB_ID&gt;Frequency_Knob_Mhz&lt;/KNOB_ID&gt;
			&lt;/Parameters&gt;
			&lt;Parameters Type=&quot;Override&quot;&gt;
				&lt;TOOLTIP_TITLE&gt;@TT_Package.AS580_UPPER_KNOB_OUTER_TITLE&lt;/TOOLTIP_TITLE&gt;
				&lt;TOOLTIP_ENTRY_0&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/TOOLTIP_ENTRY_0&gt;
			&lt;/Parameters&gt;
			&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
				&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_TopKnob_Large_INC) } els{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_TopKnob_Large_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS580_UPPER_KNOB_ACTION&lt;/TT_DESCRIPTION_ID&gt;
			&lt;/UseInputEvent&gt;
			&lt;UseTemplate Name=&quot;ASOBO_GT_Knob_Infinite&quot;&gt;
				&lt;ANIM_NAME&gt;#ANIM_NAME_LARGE_KNOB#&lt;/ANIM_NAME&gt;
				&lt;PART_ID&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/PART_ID&gt;
				&lt;CLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Inc)&lt;/CLOCKWISE_CODE&gt;
				&lt;ANTICLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Dec)&lt;/ANTICLOCKWISE_CODE&gt;
				&lt;WWISE_EVENT&gt;#WWISE_EVENT_LARGE_KNOB#&lt;/WWISE_EVENT&gt;
				&lt;THRESHOLD_INPUT&gt;0.0005&lt;/THRESHOLD_INPUT&gt;
				&lt;THRESHOLD_MOUSE&gt;0.005&lt;/THRESHOLD_MOUSE&gt;
			&lt;/UseTemplate&gt;
		&lt;/Component&gt;
		&lt;Condition NotEmpty=&quot;NODE_ID_LARGE_KNOB_BACKLIGHT&quot;&gt;
			&lt;Component ID=&quot;#NODE_ID_LARGE_KNOB_BACKLIGHT#&quot; Node=&quot;#NODE_ID_LARGE_KNOB_BACKLIGHT#&quot;&gt;
				&lt;UseTemplate Name=&quot;ASOBO_GT_Emissive_Gauge&quot;&gt;
					&lt;EMISSIVE_CODE&gt;#KNOB_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
				&lt;/UseTemplate&gt;
			&lt;/Component&gt;
		&lt;/Condition&gt;
		&lt;Component ID=&quot;#NODE_ID_SMALL_KNOB#&quot; Node=&quot;#NODE_ID_SMALL_KNOB#&quot;&gt;
			&lt;Parameters Type=&quot;Override&quot;&gt;
				&lt;KNOB_ID&gt;Frequency_Knob_Khz&lt;/KNOB_ID&gt;
				&lt;BTN_ID_EXTERNAL&gt;Frequency_Swap&lt;/BTN_ID_EXTERNAL&gt;
			&lt;/Parameters&gt;
			&lt;Parameters Type=&quot;Override&quot;&gt;
				&lt;TOOLTIP_TITLE&gt;@TT_Package.AS580_UPPER_KNOB_INNER_TITLE&lt;/TOOLTIP_TITLE&gt;
				&lt;TOOLTIP_ENTRY_0&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/TOOLTIP_ENTRY_0&gt;
				&lt;TOOLTIP_ENTRY_1&gt;#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#&lt;/TOOLTIP_ENTRY_1&gt;
			&lt;/Parameters&gt;
			&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
				&lt;TT_INTERACTION&gt;PRIMARY_DOWN+SECONDARY_DOWN&lt;/TT_INTERACTION&gt;
				&lt;TT_INTERACTION_LOCKABLE&gt;PRIMARY_DOWN&lt;/TT_INTERACTION_LOCKABLE&gt;
				&lt;BTN_ID&gt;#BTN_ID_EXTERNAL#&lt;/BTN_ID&gt;
				&lt;SET_ARG_COUNT&gt;2&lt;/SET_ARG_COUNT&gt;
				&lt;SET_STATE_EXTERNAL&gt;p0 sp0
						l0 0 == if{ (O:_PressTime) 0 &amp;gt; if{ (E:SIMULATION TIME, second) (O:_PressTime) - #LONG_CLICK_TIME# &amp;lt; if{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_TopKnob_Push) 0 (&amp;gt;O:_PressTime) } els{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_TopKnob_Push_Long) 0 (&amp;gt;O:_PressTime) } } }
						l0 1 == if{ (E:SIMULATION TIME, second) (&amp;gt;O:_PressTime) p1 (&amp;gt;O:_PressForDuration) }
					&lt;/SET_STATE_EXTERNAL&gt;
				&lt;ANIM&gt;EXTERNAL&lt;/ANIM&gt;
				&lt;BINDING_INC_0&gt;Push&lt;/BINDING_INC_0&gt;
				&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
				&lt;BINDING_DEC_0&gt;Release&lt;/BINDING_DEC_0&gt;
				&lt;BINDING_DEC_0_PARAM_0&gt;0&lt;/BINDING_DEC_0_PARAM_0&gt;
				&lt;BINDING_SET_0&gt;Push_Long&lt;/BINDING_SET_0&gt;
				&lt;BINDING_SET_0_PARAM_0&gt;1&lt;/BINDING_SET_0_PARAM_0&gt;
				&lt;BINDING_SET_0_PARAM_1&gt;#LONG_CLICK_TIME#&lt;/BINDING_SET_0_PARAM_1&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS580_UPPER_KNOB_INNER_ACTION_PUSH&lt;/TT_DESCRIPTION_ID&gt;
			&lt;/UseInputEvent&gt;
			&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
				&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_TopKnob_Small_INC) } els{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_TopKnob_Small_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS580_UPPER_KNOB_ACTION&lt;/TT_DESCRIPTION_ID&gt;
			&lt;/UseInputEvent&gt;
			&lt;UseTemplate Name=&quot;ASOBO_GT_Knob_Infinite_Push_Timed&quot;&gt;
				&lt;CURSOR_LEFT&gt;TurnLeftSmall&lt;/CURSOR_LEFT&gt;
				&lt;CURSOR_RIGHT&gt;TurnRightSmall&lt;/CURSOR_RIGHT&gt;
				&lt;ANIM_NAME_KNOB&gt;#ANIM_NAME_SMALL_KNOB#&lt;/ANIM_NAME_KNOB&gt;
				&lt;ANIM_NAME_PUSH&gt;#ANIM_NAME_SMALL_KNOB_PUSH#&lt;/ANIM_NAME_PUSH&gt;
				&lt;PART_ID&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/PART_ID&gt;
				&lt;CLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Inc)&lt;/CLOCKWISE_CODE&gt;
				&lt;ANTICLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Dec)&lt;/ANTICLOCKWISE_CODE&gt;
				&lt;LEFT_SINGLE_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#_Push)&lt;/LEFT_SINGLE_CODE&gt;
				&lt;LEFT_LEAVE_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#_Release)&lt;/LEFT_LEAVE_CODE&gt;
				&lt;TIMER_EVENTS_HANDLED_EXTERNALLY&gt;True&lt;/TIMER_EVENTS_HANDLED_EXTERNALLY&gt;
				&lt;LOCKABLE_EVENT_SECONDARY&gt;LeftRelease&lt;/LOCKABLE_EVENT_SECONDARY&gt;
				&lt;NO_LOCK_EVENT_SECONDARY&gt;RightRelease&lt;/NO_LOCK_EVENT_SECONDARY&gt;
				&lt;MOUSEFLAGS_DRAG_IM&gt;RightAll+LeftAll+Wheel+Lock+Unlock&lt;/MOUSEFLAGS_DRAG_IM&gt;
				&lt;WWISE_EVENT&gt;#WWISE_EVENT_SMALL_KNOB#&lt;/WWISE_EVENT&gt;
				&lt;WWISE_EVENT_1&gt;#WWISE_EVENT_PUSH_1#&lt;/WWISE_EVENT_1&gt;
				&lt;WWISE_EVENT_2&gt;#WWISE_EVENT_PUSH_2#&lt;/WWISE_EVENT_2&gt;
				&lt;THRESHOLD_X_INPUT&gt;0.05&lt;/THRESHOLD_X_INPUT&gt;
				&lt;THRESHOLD_X_MOUSE&gt;0.001&lt;/THRESHOLD_X_MOUSE&gt;
			&lt;/UseTemplate&gt;
		&lt;/Component&gt;
		&lt;Component ID=&quot;#NODE_ID_LOWER_KNOB#&quot; Node=&quot;#NODE_ID_LOWER_KNOB#&quot;&gt;
			&lt;Parameters Type=&quot;Override&quot;&gt;
				&lt;KNOB_ID&gt;Multifunction_Knob&lt;/KNOB_ID&gt;
				&lt;BTN_ID_EXTERNAL&gt;Multifunction_Knob_Button&lt;/BTN_ID_EXTERNAL&gt;
			&lt;/Parameters&gt;
			&lt;Parameters Type=&quot;Override&quot;&gt;
				&lt;TOOLTIP_TITLE&gt;@TT_Package.AS580_LOWER_KNOB_TITLE&lt;/TOOLTIP_TITLE&gt;
				&lt;TOOLTIP_ENTRY_0&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/TOOLTIP_ENTRY_0&gt;
				&lt;TOOLTIP_ENTRY_1&gt;#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#&lt;/TOOLTIP_ENTRY_1&gt;
			&lt;/Parameters&gt;
			&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
				&lt;BTN_ID&gt;#BTN_ID_EXTERNAL#&lt;/BTN_ID&gt;
				&lt;ANIM&gt;HOLD&lt;/ANIM&gt;
				&lt;ANIM_VAR&gt;_PushAnimVar&lt;/ANIM_VAR&gt;
				&lt;TT_INTERACTION&gt;PRIMARY_DOWN+SECONDARY_DOWN&lt;/TT_INTERACTION&gt;
				&lt;TT_INTERACTION_LOCKABLE&gt;PRIMARY_DOWN&lt;/TT_INTERACTION_LOCKABLE&gt;
				&lt;BINDING_INC_0&gt;Push&lt;/BINDING_INC_0&gt;
				&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
				&lt;SET_STATE_EXTERNAL&gt;p0 if{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_BottomKnob_Push) }&lt;/SET_STATE_EXTERNAL&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS580_LOWER_KNOB_ACTION_PUSH&lt;/TT_DESCRIPTION_ID&gt;
			&lt;/UseInputEvent&gt;
			&lt;UseInputEvent ID=&quot;AS3000&quot;&gt;
				&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_BottomKnob_Small_INC) } els{ (&amp;gt;H:AS3000_TSC_Horizontal_#ID#_BottomKnob_Small_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS580_LOWER_KNOB_ACTION&lt;/TT_DESCRIPTION_ID&gt;
			&lt;/UseInputEvent&gt;
			&lt;UseTemplate Name=&quot;ASOBO_GT_Knob_Infinite_Push&quot;&gt;
				&lt;ANIM_NAME_KNOB&gt;#ANIM_NAME_LOWER_KNOB#&lt;/ANIM_NAME_KNOB&gt;
				&lt;ANIM_NAME_PUSH&gt;#ANIM_NAME_LOWER_KNOB_PUSH#&lt;/ANIM_NAME_PUSH&gt;
				&lt;PART_ID&gt;#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#&lt;/PART_ID&gt;
				&lt;CLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Inc)&lt;/CLOCKWISE_CODE&gt;
				&lt;ANTICLOCKWISE_CODE&gt;1 (&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#KNOB_ID#_Dec)&lt;/ANTICLOCKWISE_CODE&gt;
				&lt;LEFT_SINGLE_CODE&gt;(&amp;gt;B:#INPUT_EVENT_ID_SOURCE#_#BTN_ID_EXTERNAL#_Push)&lt;/LEFT_SINGLE_CODE&gt;
				&lt;WWISE_EVENT&gt;#WWISE_EVENT_SMALL_KNOB#&lt;/WWISE_EVENT&gt;
				&lt;WWISE_EVENT_1&gt;#WWISE_EVENT_PUSH_1#&lt;/WWISE_EVENT_1&gt;
				&lt;WWISE_EVENT_2&gt;#WWISE_EVENT_PUSH_2#&lt;/WWISE_EVENT_2&gt;
			&lt;/UseTemplate&gt;
		&lt;/Component&gt;
		&lt;Condition NotEmpty=&quot;NODE_ID_LOWER_KNOB_BACKLIGHT&quot;&gt;
			&lt;Component ID=&quot;#NODE_ID_LOWER_KNOB_BACKLIGHT#&quot; Node=&quot;#NODE_ID_LOWER_KNOB_BACKLIGHT#&quot;&gt;
				&lt;UseTemplate Name=&quot;ASOBO_GT_Emissive_Gauge&quot;&gt;
					&lt;EMISSIVE_CODE&gt;#KNOB_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
				&lt;/UseTemplate&gt;
			&lt;/Component&gt;
		&lt;/Condition&gt;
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
								<li>AS3000</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>FAILURE</li>
								<li>ANIM_NEVER_FAILS</li>
								<li>INPUT_EVENT_ID_SOURCE (using ID)</li>
								<li>SCREEN_NODE_ID (using ID)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersOverride">Override</span>
						<div>
							<p class="mb_params">ParametersFn used:</p>
							<ul>
								<li>
									<a href="#g3000_gtc_backlight_var">G3000_GTC_Backlight_Var</a>
								</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>EMISSIVE_MIN</li>
								<li>EMISSIVE_MAX</li>
								<li>EMISSIVE_GAMMA</li>
								<li>EMISSIVE_INPUT (using BACKLIGHT_VAR_TYPE, BACKLIGHT_VAR_NAME)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>SCREEN_EMISSIVE_MIN (using EMISSIVE_MIN)</li>
								<li>SCREEN_EMISSIVE_MAX (using EMISSIVE_MAX)</li>
								<li>SCREEN_EMISSIVE_GAMMA (using EMISSIVE_GAMMA)</li>
								<li>SCREEN_EMISSIVE_INPUT (using EMISSIVE_INPUT)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>KNOB_EMISSIVE_MIN (using EMISSIVE_MIN)</li>
								<li>KNOB_EMISSIVE_MAX (using EMISSIVE_MAX)</li>
								<li>KNOB_EMISSIVE_GAMMA (using EMISSIVE_GAMMA)</li>
								<li>KNOB_EMISSIVE_INPUT (using EMISSIVE_INPUT)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>KEY_EMISSIVE_MIN (using EMISSIVE_MIN)</li>
								<li>KEY_EMISSIVE_MAX (using EMISSIVE_MAX)</li>
								<li>KEY_EMISSIVE_GAMMA (using EMISSIVE_GAMMA)</li>
								<li>KEY_EMISSIVE_INPUT (using EMISSIVE_INPUT)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">ParametersFn used:</p>
							<ul>
								<li>
									<a href="../common/#g3000_emissive_power_curve">G3000_Emissive_Power_Curve</a>
									<div>
										<p class="mb_params">Parameters set:</p>
										<ul>
											<li>PREFIX</li>
										</ul>
									</div>
								</li>
								<li>
									<a href="../common/#g3000_emissive_power_curve">G3000_Emissive_Power_Curve</a>
									<div>
										<p class="mb_params">Parameters set:</p>
										<ul>
											<li>PREFIX</li>
										</ul>
									</div>
								</li>
								<li>
									<a href="../common/#g3000_emissive_power_curve">G3000_Emissive_Power_Curve</a>
									<div>
										<p class="mb_params">Parameters set:</p>
										<ul>
											<li>PREFIX</li>
										</ul>
									</div>
								</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersOverride">Override</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>TOOLTIP_TITLE_SOFTKEY_1</li>
								<li>TT_DESCRIPTION_ID_SOFTKEY_1</li>
								<li>TOOLTIP_TITLE_SOFTKEY_2</li>
								<li>TT_DESCRIPTION_ID_SOFTKEY_2</li>
								<li>TOOLTIP_TITLE_SOFTKEY_3</li>
								<li>TT_DESCRIPTION_ID_SOFTKEY_3</li>
							</ul>
						</div>
					</li>
				</ul>
				<div>
					<p class="mb_params">Parameters read:</p>
					<ul>
						<li>ID</li>
					</ul>
					<p class="mb_params">Parameters set:</p>
					<ul>
						<li>KEY_ID</li>
					</ul>
					<p class="mb_params">Components:</p>
					<ul>
						<li>
							<span>AS580_Knobs_#ID#</span>
							<div>
								<p class="mb_params">Parameters read:</p>
								<ul>
									<li>NODE_ID_LARGE_KNOB</li>
									<li>NODE_ID_SMALL_KNOB</li>
									<li>NODE_ID_LOWER_KNOB</li>
								</ul>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>WWISE_EVENT_LARGE_KNOB</li>
									<li>WWISE_EVENT_SMALL_KNOB</li>
									<li>WWISE_EVENT_PUSH_1</li>
									<li>WWISE_EVENT_PUSH_2</li>
									<li>COUNT</li>
									<li>NODE_ID_LARGE_KNOB (using DISPLAY_POS)</li>
									<li>ANIM_NAME_LARGE_KNOB (using DISPLAY_POS)</li>
									<li>NODE_ID_SMALL_KNOB (using DISPLAY_POS)</li>
									<li>ANIM_NAME_SMALL_KNOB (using DISPLAY_POS)</li>
									<li>ANIM_NAME_SMALL_KNOB_PUSH (using DISPLAY_POS)</li>
									<li>NODE_ID_LOWER_KNOB (using DISPLAY_POS)</li>
									<li>ANIM_NAME_LOWER_KNOB (using DISPLAY_POS)</li>
									<li>ANIM_NAME_LOWER_KNOB_PUSH (using DISPLAY_POS)</li>
									<li>LONG_CLICK_TIME</li>
								</ul>
								<p class="mb_params">Components:</p>
								<ul>
									<li>
										<span>#NODE_ID_LARGE_KNOB# (Node: #NODE_ID_LARGE_KNOB#)</span>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>KNOB_ID</li>
												<li>TOOLTIP_TITLE</li>
												<li>TOOLTIP_ENTRY_0 (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
												<li>SET_STATE_EXTERNAL (using ID)</li>
												<li>TT_DESCRIPTION_ID</li>
											</ul>
											<p> </p>
<p class="mb_params">Templates used:</p>
											<ul>
												<li>
													<span>ASOBO_GT_Knob_Infinite</span>
													<div>
														<p class="mb_params">Parameters set:</p>
														<ul>
															<li>ANIM_NAME (using ANIM_NAME_LARGE_KNOB)</li>
															<li>PART_ID (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>CLOCKWISE_CODE (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>ANTICLOCKWISE_CODE (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>WWISE_EVENT (using WWISE_EVENT_LARGE_KNOB)</li>
															<li>THRESHOLD_INPUT</li>
															<li>THRESHOLD_MOUSE</li>
														</ul>
													</div>
												</li>
											</ul>
										</div>
									</li>
									<li>
										<span>#NODE_ID_SMALL_KNOB# (Node: #NODE_ID_SMALL_KNOB#)</span>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>KNOB_ID</li>
												<li>BTN_ID_EXTERNAL</li>
												<li>TOOLTIP_TITLE</li>
												<li>TOOLTIP_ENTRY_0 (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
												<li>TOOLTIP_ENTRY_1 (using INPUT_EVENT_ID_SOURCE, BTN_ID_EXTERNAL)</li>
												<li>TT_INTERACTION</li>
												<li>TT_INTERACTION_LOCKABLE</li>
												<li>BTN_ID (using BTN_ID_EXTERNAL)</li>
												<li>SET_ARG_COUNT</li>
												<li>SET_STATE_EXTERNAL (using LONG_CLICK_TIME, ID)</li>
												<li>ANIM</li>
												<li>BINDING_INC_0</li>
												<li>BINDING_INC_0_PARAM_0</li>
												<li>BINDING_DEC_0</li>
												<li>BINDING_DEC_0_PARAM_0</li>
												<li>BINDING_SET_0</li>
												<li>BINDING_SET_0_PARAM_0</li>
												<li>BINDING_SET_0_PARAM_1 (using LONG_CLICK_TIME)</li>
												<li>TT_DESCRIPTION_ID</li>
												<li>SET_STATE_EXTERNAL (using ID)</li>
											</ul>
											<p> </p>
<p class="mb_params">Templates used:</p>
											<ul>
												<li>
													<span>ASOBO_GT_Knob_Infinite_Push_Timed</span>
													<div>
														<p class="mb_params">Parameters set:</p>
														<ul>
															<li>CURSOR_LEFT</li>
															<li>CURSOR_RIGHT</li>
															<li>ANIM_NAME_KNOB (using ANIM_NAME_SMALL_KNOB)</li>
															<li>ANIM_NAME_PUSH (using ANIM_NAME_SMALL_KNOB_PUSH)</li>
															<li>PART_ID (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>CLOCKWISE_CODE (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>ANTICLOCKWISE_CODE (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>LEFT_SINGLE_CODE (using INPUT_EVENT_ID_SOURCE, BTN_ID_EXTERNAL)</li>
															<li>LEFT_LEAVE_CODE (using INPUT_EVENT_ID_SOURCE, BTN_ID_EXTERNAL)</li>
															<li>TIMER_EVENTS_HANDLED_EXTERNALLY</li>
															<li>LOCKABLE_EVENT_SECONDARY</li>
															<li>NO_LOCK_EVENT_SECONDARY</li>
															<li>MOUSEFLAGS_DRAG_IM</li>
															<li>WWISE_EVENT (using WWISE_EVENT_SMALL_KNOB)</li>
															<li>WWISE_EVENT_1 (using WWISE_EVENT_PUSH_1)</li>
															<li>WWISE_EVENT_2 (using WWISE_EVENT_PUSH_2)</li>
															<li>THRESHOLD_X_INPUT</li>
															<li>THRESHOLD_X_MOUSE</li>
														</ul>
													</div>
												</li>
											</ul>
										</div>
									</li>
									<li>
										<span>#NODE_ID_LOWER_KNOB# (Node: #NODE_ID_LOWER_KNOB#)</span>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>KNOB_ID</li>
												<li>BTN_ID_EXTERNAL</li>
												<li>TOOLTIP_TITLE</li>
												<li>TOOLTIP_ENTRY_0 (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
												<li>TOOLTIP_ENTRY_1 (using INPUT_EVENT_ID_SOURCE, BTN_ID_EXTERNAL)</li>
												<li>BTN_ID (using BTN_ID_EXTERNAL)</li>
												<li>ANIM</li>
												<li>ANIM_VAR</li>
												<li>TT_INTERACTION</li>
												<li>TT_INTERACTION_LOCKABLE</li>
												<li>BINDING_INC_0</li>
												<li>BINDING_INC_0_PARAM_0</li>
												<li>SET_STATE_EXTERNAL (using ID)</li>
												<li>TT_DESCRIPTION_ID</li>
											</ul>
											<p> </p>
<p class="mb_params">Templates used:</p>
											<ul>
												<li>
													<span>ASOBO_GT_Knob_Infinite_Push</span>
													<div>
														<p class="mb_params">Parameters set:</p>
														<ul>
															<li>ANIM_NAME_KNOB (using ANIM_NAME_LOWER_KNOB)</li>
															<li>ANIM_NAME_PUSH (using ANIM_NAME_LOWER_KNOB_PUSH)</li>
															<li>PART_ID (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>CLOCKWISE_CODE (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>ANTICLOCKWISE_CODE (using INPUT_EVENT_ID_SOURCE, KNOB_ID)</li>
															<li>LEFT_SINGLE_CODE (using INPUT_EVENT_ID_SOURCE, BTN_ID_EXTERNAL)</li>
															<li>WWISE_EVENT (using WWISE_EVENT_SMALL_KNOB)</li>
															<li>WWISE_EVENT_1 (using WWISE_EVENT_PUSH_1)</li>
															<li>WWISE_EVENT_2 (using WWISE_EVENT_PUSH_2)</li>
														</ul>
													</div>
												</li>
											</ul>
										</div>
									</li>
								</ul>
								<p class="mb_params">Condition: Valid(NO_KNOB_BACKLIGHT)</p>
								<ul>
									
									<li>
										<div>
											<div class="collapsible">Case: False</div>
											<div class="collapsibleContent">
												<p class="mb_params">Parameters set:</p>
												<ul>
													<li>NODE_ID_LARGE_KNOB_BACKLIGHT (using DISPLAY_POS)</li>
													<li>NODE_ID_LOWER_KNOB_BACKLIGHT (using DISPLAY_POS)</li>
												</ul>
											</div>
										</div>
									</li>
								</ul>
								<p class="mb_params">Condition: NotEmpty(NODE_ID_LARGE_KNOB_BACKLIGHT)</p>
								<ul>
									
									<li>
										<div>
											<div class="collapsible">Case: True</div>
											<div class="collapsibleContent">
												<p class="mb_params">Parameters read:</p>
												<ul>
													<li>NODE_ID_LARGE_KNOB_BACKLIGHT</li>
												</ul>
												<p class="mb_params">Components:</p>
												<ul>
													<li>
														<span>#NODE_ID_LARGE_KNOB_BACKLIGHT# (Node: #NODE_ID_LARGE_KNOB_BACKLIGHT#)</span>
														<div>
															<p> </p>
<p class="mb_params">Templates used:</p>
															<ul>
																<li>
																	<span>ASOBO_GT_Emissive_Gauge</span>
																	<div>
																		<p class="mb_params">Parameters set:</p>
																		<ul>
																			<li>EMISSIVE_CODE (using KNOB_EMISSIVE_CODE)</li>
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
								<p class="mb_params">Condition: NotEmpty(NODE_ID_LOWER_KNOB_BACKLIGHT)</p>
								<ul>
									
									<li>
										<div>
											<div class="collapsible">Case: True</div>
											<div class="collapsibleContent">
												<p class="mb_params">Parameters read:</p>
												<ul>
													<li>NODE_ID_LOWER_KNOB_BACKLIGHT</li>
												</ul>
												<p class="mb_params">Components:</p>
												<ul>
													<li>
														<span>#NODE_ID_LOWER_KNOB_BACKLIGHT# (Node: #NODE_ID_LOWER_KNOB_BACKLIGHT#)</span>
														<div>
															<p> </p>
<p class="mb_params">Templates used:</p>
															<ul>
																<li>
																	<span>ASOBO_GT_Emissive_Gauge</span>
																	<div>
																		<p class="mb_params">Parameters set:</p>
																		<ul>
																			<li>EMISSIVE_CODE (using KNOB_EMISSIVE_CODE)</li>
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
						</li>
					</ul>
					<p> </p>
<p class="mb_params">Templates used:</p>
					<ul>
						<li>
							<span>ASOBO_AS3000_TSC_Screen_Template</span>
							<div>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>NODE_ID (using SCREEN_NODE_ID)</li>
									<li>AS3000</li>
									<li>USE_STATIC_SCREEN_EMISSIVE</li>
									<li>EMISSIVE_CODE (using SCREEN_EMISSIVE_CODE)</li>
								</ul>
							</div>
						</li>
						<li>
							<span>ASOBO_AS3000_Softkey_Template</span>
							<div>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>NODE_ID (using KEY_ID, DISPLAY_POS, SUFFIX_ID)</li>
									<li>ANIM_NAME (using KEY_ID, DISPLAY_POS, SUFFIX_ID)</li>
									<li>PART_ID (using KEY_ID, DISPLAY_POS)</li>
									<li>HTML_KEY (using ID, KEY_ID)</li>
									<li>BTN_ID (using KEY_ID)</li>
									<li>EMISSIVE_CODE (using KEY_EMISSIVE_CODE)</li>
									<li>TOOLTIP_TITLE_SOFTKEY (using KEY_ID)</li>
									<li>TT_DESCRIPTION_ID_SOFTKEY (using KEY_ID)</li>
									<li>TT_DESCRIPTION_INDEX</li>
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
				<h4 id="g3000_gtc_backlight_var">G3000_GTC_Backlight_Var</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;ParametersFn Name=&quot;G3000_GTC_Backlight_Var&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;RETURN_TYPE_PARAM_NAME&gt;BACKLIGHT_VAR_TYPE&lt;/RETURN_TYPE_PARAM_NAME&gt;
		&lt;RETURN_NAME_PARAM_NAME&gt;BACKLIGHT_VAR_NAME&lt;/RETURN_NAME_PARAM_NAME&gt;
		&lt;ID&gt;1&lt;/ID&gt;
	&lt;/Parameters&gt;
	&lt;ReturnParameters&gt;
		&lt;#RETURN_TYPE_PARAM_NAME#&gt;L:1&lt;/#RETURN_TYPE_PARAM_NAME#&gt;
		&lt;#RETURN_NAME_PARAM_NAME#&gt;WTG3000_Gtc_Backlight_#ID#&lt;/#RETURN_NAME_PARAM_NAME#&gt;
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
								<li>RETURN_TYPE_PARAM_NAME</li>
								<li>RETURN_NAME_PARAM_NAME</li>
								<li>ID</li>
							</ul>
						</div>
					</li>
				</ul>
				<p class="mb_params">Return parameters:</p>
				<div class="returnParametersContent">
					<div>
						<p class="mb_params">Parameters set:</p>
						<ul>
							<li>#RETURN_TYPE_PARAM_NAME#</li>
							<li>#RETURN_NAME_PARAM_NAME# (using ID)</li>
						</ul>
					</div>
				</div>
			</li>
		</ul>
  <p> </p>

