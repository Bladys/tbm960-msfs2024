# Controls<no value>
<a href="..\..\..\..\..\template-explorer\" class="link_back_header">[Go back to index]</a>
		<h2 id="top">WorkingTitle\GlassCockpit\G3000v2\BehaviorsV1\Controls.xml</h2>
		<div class="collapsible">Source XML</div>
		<div class="xmlSource collapsibleContent">&lt;ModelBehaviors&gt;
	&lt;Include ModelBehaviorFile=&quot;Asobo\Generic.xml&quot;/&gt;
	&lt;Include ModelBehaviorFile=&quot;Asobo\Common.xml&quot;/&gt;
	&lt;Include ModelBehaviorFile=&quot;Asobo\GlassCockpit\Inputs\AS1000_Inputs.xml&quot;/&gt;
	&lt;Include ModelBehaviorFile=&quot;Asobo\GlassCockpit\AS1000.xml&quot;/&gt;

	&lt;!-- G3000 Baro Knob --&gt;

	&lt;Template Name=&quot;WT_G3000_Knob_Baro_Template&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;NODE_ID&gt;AUTOPILOT_Knob_Baro_#ID#&lt;/NODE_ID&gt;
			&lt;PART_ID&gt;AUTOPILOT_Knob_Baro&lt;/PART_ID&gt;
			&lt;KNOB_ID&gt;Baro_#ID#&lt;/KNOB_ID&gt;
			&lt;BTN_ID_EXTERNAL&gt;Baro_#ID#_Sync&lt;/BTN_ID_EXTERNAL&gt;
			&lt;INPUT_EVENT_ID_SOURCE&gt;AUTOPILOT&lt;/INPUT_EVENT_ID_SOURCE&gt;
			&lt;ANIM_NAME&gt;AUTOPILOT_Knob_Baro_#ID#&lt;/ANIM_NAME&gt;
			&lt;WWISE_EVENT_1&gt;autopilot_knob_push_button_on&lt;/WWISE_EVENT_1&gt;
			&lt;WWISE_EVENT_2&gt;autopilot_knob_push_button_off&lt;/WWISE_EVENT_2&gt;
			&lt;COUNT&gt;36&lt;/COUNT&gt;
			&lt;THRESHOLD_X_INPUT&gt;0.05&lt;/THRESHOLD_X_INPUT&gt;
			&lt;THRESHOLD_X_MOUSE&gt;0.01&lt;/THRESHOLD_X_MOUSE&gt;
			&lt;THRESHOLD_INPUT&gt;0.05&lt;/THRESHOLD_INPUT&gt;
			&lt;THRESHOLD_MOUSE&gt;0.01&lt;/THRESHOLD_MOUSE&gt;
			&lt;WWISE_EVENT&gt;autopilot_knob&lt;/WWISE_EVENT&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;ANIM_NAME_KNOB&gt;#ANIM_NAME#&lt;/ANIM_NAME_KNOB&gt;
			&lt;ANIM_NAME_PUSH&gt;AUTOPILOT_Knob_Baro_#ID#_push&lt;/ANIM_NAME_PUSH&gt;
			&lt;BARO_KEY_ID&gt;#ID#&lt;/BARO_KEY_ID&gt;
			&lt;BARO_TT_ID&gt;#ID#&lt;/BARO_TT_ID&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:AS3000_PFD_#BARO_KEY_ID#_BARO_INC) } els{ (&amp;gt;H:AS3000_PFD_#BARO_KEY_ID#_BARO_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
			&lt;PUSH_SET_STATE_EXTERNAL&gt;(&amp;gt;H:AS3000_PFD_#BARO_KEY_ID#_BARO_PUSH)&lt;/PUSH_SET_STATE_EXTERNAL&gt;
			&lt;GET_BARO&gt;(L:WTG3000_PFD_Altimeter_Baro_TT:#BARO_TT_ID#, inHg)&lt;/GET_BARO&gt;
		&lt;/Parameters&gt;

		&lt;Component ID=&quot;#NODE_ID#&quot; Node=&quot;#NODE_ID#&quot;&gt;
			&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Push_Event_Only_Template&quot;&gt;
				&lt;BTN_ID&gt;#BTN_ID_EXTERNAL#&lt;/BTN_ID&gt;
				&lt;EVENT_TYPE&gt;PUSH&lt;/EVENT_TYPE&gt;
				&lt;SET_STATE_EXTERNAL&gt;#PUSH_SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_KNOB_BARO_ACTION_SET&lt;/TT_DESCRIPTION_ID&gt;
				&lt;Condition Valid=&quot;TT_DESCRIPTION_ID_BTN_IS_DYNAMIC&quot;&gt;
					&lt;TT_DESCRIPTION_IS_DYNAMIC&gt;#TT_DESCRIPTION_ID_BTN_IS_DYNAMIC#&lt;/TT_DESCRIPTION_IS_DYNAMIC&gt;
				&lt;/Condition&gt;
			&lt;/UseTemplate&gt;
			&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Knob_Template&quot;&gt;
				&lt;SET_STATE_EXTERNAL&gt;#SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_KNOB_BARO_ACTION&lt;/TT_DESCRIPTION_ID&gt;
				&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_KNOB_BARO_TITLE&lt;/TOOLTIP_TITLE&gt;
				&lt;GET_TT_VALUE_STATE&gt;#GET_BARO# sp0&lt;/GET_TT_VALUE_STATE&gt;
				&lt;FORMAT_VALUE&gt;l0 &apos;%.2fIN&apos; @sprintf&lt;/FORMAT_VALUE&gt;
			&lt;/UseTemplate&gt;
		&lt;/Component&gt;
	&lt;/Template&gt;

	&lt;!-- G3000 Course Knob --&gt;

	&lt;Template Name=&quot;WT_G3000_Knob_Course_Template&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;ID&gt;1&lt;/ID&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;NODE_ID&gt;AUTOPILOT_Knob_Course_#ID#&lt;/NODE_ID&gt;
			&lt;PART_ID&gt;AUTOPILOT_Knob_Course&lt;/PART_ID&gt;
			&lt;KNOB_ID&gt;Course_#ID#&lt;/KNOB_ID&gt;
			&lt;BTN_ID_EXTERNAL&gt;Course_#ID#_Sync&lt;/BTN_ID_EXTERNAL&gt;
			&lt;ANIM_NAME&gt;AUTOPILOT_Knob_Course_#ID#&lt;/ANIM_NAME&gt;

			&lt;COUNT&gt;72&lt;/COUNT&gt;
			&lt;THRESHOLD_X_INPUT&gt;0.01&lt;/THRESHOLD_X_INPUT&gt;
			&lt;THRESHOLD_X_MOUSE&gt;0.002&lt;/THRESHOLD_X_MOUSE&gt;
			&lt;THRESHOLD_INPUT&gt;0.01&lt;/THRESHOLD_INPUT&gt;
			&lt;THRESHOLD_MOUSE&gt;0.002&lt;/THRESHOLD_MOUSE&gt;
			&lt;WWISE_EVENT&gt;autopilot_knob_turn&lt;/WWISE_EVENT&gt;
			&lt;WWISE_EVENT_1&gt;autopilot_knob_push_button_on&lt;/WWISE_EVENT_1&gt;
			&lt;WWISE_EVENT_2&gt;autopilot_knob_push_button_off&lt;/WWISE_EVENT_2&gt;
			&lt;INCREMENT&gt;1&lt;/INCREMENT&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;COURSE_KEY_ID&gt;#ID#&lt;/COURSE_KEY_ID&gt;
			&lt;ANIM_NAME_KNOB&gt;#ANIM_NAME#&lt;/ANIM_NAME_KNOB&gt;
			&lt;ANIM_NAME_PUSH&gt;AUTOPILOT_Knob_Course_#ID#_push&lt;/ANIM_NAME_PUSH&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:AS3000_PFD_#COURSE_KEY_ID#_CRS_INC) } els{ (&amp;gt;H:AS3000_PFD_#COURSE_KEY_ID#_CRS_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
			&lt;PUSH_SET_STATE_EXTERNAL&gt;(&amp;gt;H:AS3000_PFD_#COURSE_KEY_ID#_CRS_PUSH)&lt;/PUSH_SET_STATE_EXTERNAL&gt;
			&lt;GET_COURSE&gt;(A:GPS OBS VALUE, degree) (A:NAV OBS:2, degree) (A:NAV OBS:1, degree) 3 (L:WTGarmin_Nav_ActiveNavSource:1) case&lt;/GET_COURSE&gt;
		&lt;/Parameters&gt;

		&lt;Component ID=&quot;#NODE_ID#&quot; Node=&quot;#NODE_ID#&quot;&gt;
			&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Push_Event_Only_Template&quot;&gt;
				&lt;BTN_ID&gt;#BTN_ID_EXTERNAL#&lt;/BTN_ID&gt;
				&lt;EVENT_TYPE&gt;PUSH&lt;/EVENT_TYPE&gt;
				&lt;SET_STATE_EXTERNAL&gt;#PUSH_SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_KNOB_COURSE_ACTION_PUSH&lt;/TT_DESCRIPTION_ID&gt;
			&lt;/UseTemplate&gt;
			&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Knob_Template&quot;&gt;
				&lt;SET_STATE_EXTERNAL&gt;#SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_KNOB_COURSE_ACTION_ADJUST&lt;/TT_DESCRIPTION_ID&gt;
				&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_KNOB_COURSE_TITLE&lt;/TOOLTIP_TITLE&gt;
				&lt;FORMAT_VALUE&gt;l0 &apos;%d°&apos; @sprintf&lt;/FORMAT_VALUE&gt;
				&lt;GET_TT_VALUE_STATE&gt;#GET_COURSE# sp0&lt;/GET_TT_VALUE_STATE&gt;
			&lt;/UseTemplate&gt;
		&lt;/Component&gt;
	&lt;/Template&gt;

	&lt;!-- G3000 Joystick --&gt;

	&lt;Template Name=&quot;WT_G3000_Joystick_Template&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;ANIM_NAME_L_R&gt;#AS1000#_Joystick_Range_L_R#SUFFIX_ID#&lt;/ANIM_NAME_L_R&gt;
			&lt;ANIM_NAME_DN_UP&gt;#AS1000#_Joystick_Range_DN_UP#SUFFIX_ID#&lt;/ANIM_NAME_DN_UP&gt;
			&lt;ANIM_NAME_KNOB&gt;#AS1000#_Joystick_Range_Knob#SUFFIX_ID#&lt;/ANIM_NAME_KNOB&gt;
			&lt;ANIM_NAME_PUSH&gt;#AS1000#_Joystick_Range_Push#SUFFIX_ID#&lt;/ANIM_NAME_PUSH&gt;
			&lt;VAR_NAME&gt;#AS1000#_Joystick_Range_#ID#_Interacting&lt;/VAR_NAME&gt;
			&lt;NODE_ID&gt;#AS1000#_Joystick_Range_Knob#SUFFIX_ID#&lt;/NODE_ID&gt;
			&lt;PAN_NODE_ID&gt;#AS1000#_Joystick_Range_Pan#SUFFIX_ID#&lt;/PAN_NODE_ID&gt;

			&lt;THRESHOLD_X_INPUT&gt;0.1&lt;/THRESHOLD_X_INPUT&gt;
			&lt;THRESHOLD_X_MOUSE&gt;0.01&lt;/THRESHOLD_X_MOUSE&gt;
			&lt;THRESHOLD_Y_INPUT&gt;0.1&lt;/THRESHOLD_Y_INPUT&gt;
			&lt;THRESHOLD_Y_MOUSE&gt;0.01&lt;/THRESHOLD_Y_MOUSE&gt;
		&lt;/Parameters&gt;
		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;KNOB_X_ID&gt;#FUNCTION#_#FUNCTION_ID#_Range_Pan_X&lt;/KNOB_X_ID&gt;
			&lt;KNOB_Y_ID&gt;#FUNCTION#_#FUNCTION_ID#_Range_Pan_Y&lt;/KNOB_Y_ID&gt;
			&lt;KNOB_ZOOM_ID&gt;#FUNCTION#_#FUNCTION_ID#_Range_Zoom&lt;/KNOB_ZOOM_ID&gt;
			&lt;BTN_ID_CURSOR&gt;#FUNCTION#_#FUNCTION_ID#_Range_Cursor&lt;/BTN_ID_CURSOR&gt;
		&lt;/Parameters&gt;
		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;JOYSTICK_X_CODE_LEFT&gt;1 (&amp;gt;B:AS1000_#KNOB_X_ID#_Left)&lt;/JOYSTICK_X_CODE_LEFT&gt;
			&lt;JOYSTICK_X_CODE_RIGHT&gt;1 (&amp;gt;B:AS1000_#KNOB_X_ID#_Right)&lt;/JOYSTICK_X_CODE_RIGHT&gt;
			&lt;JOYSTICK_Y_CODE_DOWN&gt;1 (&amp;gt;B:AS1000_#KNOB_Y_ID#_Down)&lt;/JOYSTICK_Y_CODE_DOWN&gt;
			&lt;JOYSTICK_Y_CODE_UP&gt;1 (&amp;gt;B:AS1000_#KNOB_Y_ID#_Up)&lt;/JOYSTICK_Y_CODE_UP&gt;
			&lt;WHEEL_UP_CODE&gt;(&amp;gt;B:AS1000_#KNOB_ZOOM_ID#_Out)&lt;/WHEEL_UP_CODE&gt;
			&lt;WHEEL_DOWN_CODE&gt;(&amp;gt;B:AS1000_#KNOB_ZOOM_ID#_In)&lt;/WHEEL_DOWN_CODE&gt;
			&lt;LEFT_SINGLE_CODE_DEFAULT_IM&gt;(&amp;gt;B:AS1000_#BTN_ID_CURSOR#_Push) &lt;/LEFT_SINGLE_CODE_DEFAULT_IM&gt;
		&lt;/Parameters&gt;
		&lt;Component ID=&quot;#NODE_ID#&quot; Node=&quot;#NODE_ID#&quot;&gt;
			&lt;Parameters Type=&quot;Override&quot;&gt;
				&lt;TOOLTIP_TITLE&gt;@TT_Package.AS1000_PFD_JOYSTICK_RANGE_KNOB_TITLE&lt;/TOOLTIP_TITLE&gt;
				&lt;TOOLTIP_ENTRY_0&gt;AS1000_#KNOB_X_ID#&lt;/TOOLTIP_ENTRY_0&gt;
				&lt;TOOLTIP_ENTRY_1&gt;AS1000_#KNOB_Y_ID#&lt;/TOOLTIP_ENTRY_1&gt;
				&lt;TOOLTIP_ENTRY_2&gt;AS1000_#KNOB_ZOOM_ID#&lt;/TOOLTIP_ENTRY_2&gt;
				&lt;TOOLTIP_ENTRY_3&gt;AS1000_#BTN_ID_CURSOR#&lt;/TOOLTIP_ENTRY_3&gt;
			&lt;/Parameters&gt;
			&lt;UseInputEvent ID=&quot;AS1000&quot;&gt;
				&lt;KNOB_ID&gt;#KNOB_X_ID#&lt;/KNOB_ID&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS570_JOYSTICK_POINTER_ACTION&lt;/TT_DESCRIPTION_ID&gt;
				&lt;TT_ICON&gt;MOVE_AXIS_X&lt;/TT_ICON&gt;
				&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_JOYSTICK_RIGHT) } els{ (&amp;gt;H:#KEY_PREFIX#_JOYSTICK_LEFT) }&lt;/SET_STATE_EXTERNAL&gt;
				&lt;BINDING_INC_0&gt;Right&lt;/BINDING_INC_0&gt;
				&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
				&lt;BINDING_DEC_0&gt;Left&lt;/BINDING_DEC_0&gt;
				&lt;BINDING_DEC_0_PARAM_0&gt;1&lt;/BINDING_DEC_0_PARAM_0&gt;
				&lt;NO_ANIM_VAR_UPDATE&gt;True&lt;/NO_ANIM_VAR_UPDATE&gt;
			&lt;/UseInputEvent&gt;
			&lt;UseInputEvent ID=&quot;AS1000&quot;&gt;
				&lt;KNOB_ID&gt;#KNOB_Y_ID#&lt;/KNOB_ID&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS570_JOYSTICK_POINTER_ACTION&lt;/TT_DESCRIPTION_ID&gt;
				&lt;TT_ICON&gt;MOVE_AXIS_Y&lt;/TT_ICON&gt;
				&lt;TT_INTERACTION&gt;PRIMARY_DOWN+Y_AXIS&lt;/TT_INTERACTION&gt;
				&lt;TT_INTERACTION_LOCKABLE&gt;Y_AXIS&lt;/TT_INTERACTION_LOCKABLE&gt;
				&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_JOYSTICK_UP) } els{ (&amp;gt;H:#KEY_PREFIX#_JOYSTICK_DOWN) }&lt;/SET_STATE_EXTERNAL&gt;
				&lt;BINDING_INC_0&gt;Up&lt;/BINDING_INC_0&gt;
				&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
				&lt;BINDING_DEC_0&gt;Down&lt;/BINDING_DEC_0&gt;
				&lt;BINDING_DEC_0_PARAM_0&gt;1&lt;/BINDING_DEC_0_PARAM_0&gt;
				&lt;NO_ANIM_VAR_UPDATE&gt;True&lt;/NO_ANIM_VAR_UPDATE&gt;
			&lt;/UseInputEvent&gt;
			&lt;UseInputEvent ID=&quot;AS1000&quot;&gt;
				&lt;KNOB_ID&gt;#KNOB_ZOOM_ID#&lt;/KNOB_ID&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS1000_PFD_JOYSTICK_RANGE_KNOB_ACTION&lt;/TT_DESCRIPTION_ID&gt;
				&lt;TT_INTERACTION&gt;PRIMARY_DOWN+INCREASE+DECREASE&lt;/TT_INTERACTION&gt;
				&lt;TT_INTERACTION_LOCKABLE&gt;INCREASE+DECREASE&lt;/TT_INTERACTION_LOCKABLE&gt;
				&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_RANGE_INC) } els{ (&amp;gt;H:#KEY_PREFIX#_RANGE_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
				&lt;BINDING_INC_0&gt;Out&lt;/BINDING_INC_0&gt;
				&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
				&lt;BINDING_INC_0_EVENT_ID&gt;G1000_#FUNCTION#_#FUNCTION_ID#_ZOOMOUT_BUTTON&lt;/BINDING_INC_0_EVENT_ID&gt;
				&lt;BINDING_DEC_0&gt;In&lt;/BINDING_DEC_0&gt;
				&lt;BINDING_DEC_0_PARAM_0&gt;1&lt;/BINDING_DEC_0_PARAM_0&gt;
				&lt;BINDING_DEC_0_EVENT_ID&gt;G1000_#FUNCTION#_#FUNCTION_ID#_ZOOMIN_BUTTON&lt;/BINDING_DEC_0_EVENT_ID&gt;
			&lt;/UseInputEvent&gt;
			&lt;UseTemplate Name=&quot;ASOBO_AS1000_Push_Event_Only_Template&quot;&gt;
				&lt;BTN_ID&gt;#BTN_ID_CURSOR#&lt;/BTN_ID&gt;
				&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS1000_PFD_JOYSTICK_RANGE_KNOB_ACTION_SET&lt;/TT_DESCRIPTION_ID&gt;
				&lt;SET_STATE_EXTERNAL&gt;(&amp;gt;H:#KEY_PREFIX#_JOYSTICK_PUSH)&lt;/SET_STATE_EXTERNAL&gt;
				&lt;BINDING_INC_0_EVENT_ID&gt;G1000_#FUNCTION#_#FUNCTION_ID#_CURSOR_BUTTON&lt;/BINDING_INC_0_EVENT_ID&gt;
				&lt;TT_VALUE&gt;(L:WTG3000_#FUNCTION#_MapShowCursor:#FUNCTION_ID#) if{ @TT_On } els{ @TT_Off }&lt;/TT_VALUE&gt;
				&lt;TT_VALUE_IS_DYNAMIC&gt;True&lt;/TT_VALUE_IS_DYNAMIC&gt;
			&lt;/UseTemplate&gt;
			&lt;UseTemplate Name=&quot;ASOBO_GT_Joystick_Interaction_Knob&quot;&gt;
				&lt;!-- Spacial case for DRAG_IM to condense inputs to only one node --&gt;
				&lt;UPDATE_FREQUENCY&gt;20&lt;/UPDATE_FREQUENCY&gt;
				&lt;ADDITIONAL_EVENT_HANDLING&gt;(M:Event) &apos;LeftSingle&apos; &apos;RightSingle&apos; (M:InputType) 1 == ? scmi 0 == if{ (&amp;gt;B:AS1000_#BTN_ID_CURSOR#_Push) quit }&lt;/ADDITIONAL_EVENT_HANDLING&gt;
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

	&lt;!-- G3000 Detached PFD control panel --&gt;

	&lt;Template Name=&quot;WT_G3000_Detached_Control_Panel_Template&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;AS1000&gt;AS1000&lt;/AS1000&gt;
			&lt;DISPLAY&gt;PFD&lt;/DISPLAY&gt;
			&lt;ID&gt;1&lt;/ID&gt;
			&lt;MIN_EMISSIVE_PERCENT&gt;0.02&lt;/MIN_EMISSIVE_PERCENT&gt;
			&lt;MAX_EMISSIVE_PERCENT&gt;1&lt;/MAX_EMISSIVE_PERCENT&gt;
			&lt;POTENTIOMETER&gt;30&lt;/POTENTIOMETER&gt;
			&lt;LIGHT_DIMMING_SCALE&gt;0.3&lt;/LIGHT_DIMMING_SCALE&gt;
			&lt;ANIM_NEVER_FAILS/&gt;
		&lt;/Parameters&gt;
		&lt;UseTemplate Name=&quot;ASOBO_GT_Helper_Suffix_ID_Appender&quot;&gt;
			&lt;TEMPLATE_TO_CALL&gt;WT_G3000_Detached_Control_Panel_SubTemplate&lt;/TEMPLATE_TO_CALL&gt;
			&lt;Switch&gt;
				&lt;Case Check=&quot;SIMVAR_POWER_SETTING&quot;&gt;
					&lt;GET_POTENTIOMETER&gt;(A:#SIMVAR_POWER_SETTING#, Percent over 100)&lt;/GET_POTENTIOMETER&gt;
				&lt;/Case&gt;
				&lt;Default&gt;
					&lt;GET_POTENTIOMETER&gt;(A:LIGHT POTENTIOMETER:#POTENTIOMETER#, Percent over 100)&lt;/GET_POTENTIOMETER&gt;
				&lt;/Default&gt;
			&lt;/Switch&gt;
		&lt;/UseTemplate&gt;
	&lt;/Template&gt;
	&lt;Template Name=&quot;WT_G3000_Detached_Control_Panel_SubTemplate&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;KEY_PREFIX&gt;#AS1000#_#DISPLAY#&lt;/KEY_PREFIX&gt;
			&lt;Condition Check=&quot;CIRCUIT_ID&quot;&gt;
				&lt;True&gt;
					&lt;FAILURE&gt;(A:CIRCUIT ON:#CIRCUIT_ID#, Bool)&lt;/FAILURE&gt;
				&lt;/True&gt;
				&lt;False&gt;
					&lt;FAILURE&gt;(A:CIRCUIT GENERAL PANEL ON, Bool)&lt;/FAILURE&gt;
				&lt;/False&gt;
			&lt;/Condition&gt;
			&lt;EMISSIVE_CODE&gt;#GET_POTENTIOMETER# #LIGHT_DIMMING_SCALE# * #MAX_EMISSIVE_PERCENT# #MIN_EMISSIVE_PERCENT# - * #MIN_EMISSIVE_PERCENT# +&lt;/EMISSIVE_CODE&gt;
			&lt;FUNCTION&gt;Control_Panel&lt;/FUNCTION&gt;
			&lt;FUNCTION_ID&gt;#ID#&lt;/FUNCTION_ID&gt;
		&lt;/Parameters&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;RANGE_KEY_PREFIX&gt;#KEY_PREFIX#&lt;/RANGE_KEY_PREFIX&gt;
		&lt;/Parameters&gt;
		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;Condition Valid=&quot;INCLUDE_DISPLAY_NAME_IN_NODE_ID&quot;&gt;
				&lt;AS1000&gt;#AS1000#_#DISPLAY#&lt;/AS1000&gt;
			&lt;/Condition&gt;
		&lt;/Parameters&gt;
		&lt;Component ID=&quot;#AS1000#_Control_Panel_#ID#&quot;&gt;
			&lt;!-- BARO --&gt;
			&lt;UseTemplate Name=&quot;WT_G3000_Knob_Baro_Template&quot;&gt;
				&lt;NODE_ID&gt;#AS1000#_Knob_Baro_#ID#&lt;/NODE_ID&gt;
				&lt;ANIM_NAME_KNOB&gt;#AS1000#_Knob_Baro_#ID#&lt;/ANIM_NAME_KNOB&gt;
				&lt;ANIM_NAME_PUSH&gt;#AS1000#_Knob_Baro_Push_#ID#&lt;/ANIM_NAME_PUSH&gt;
				&lt;PART_ID&gt;#AS1000#_Knob_Baro_#ID#&lt;/PART_ID&gt;
				&lt;KNOB_ID&gt;#FUNCTION#_#ID#_Baro&lt;/KNOB_ID&gt;
				&lt;BTN_ID_EXTERNAL&gt;#FUNCTION#_#ID#_Baro_Sync&lt;/BTN_ID_EXTERNAL&gt;
			&lt;/UseTemplate&gt;

			&lt;!-- Buttons --&gt;
			&lt;UseTemplate Name=&quot;ASOBO_AS1000_Common_Buttons_Template&quot;&gt;
				&lt;NO_MENU&gt;True&lt;/NO_MENU&gt;
				&lt;NO_DISPLAY_IN_NODE_ID&gt;True&lt;/NO_DISPLAY_IN_NODE_ID&gt;
				&lt;IS_INOP&gt;True&lt;/IS_INOP&gt;
			&lt;/UseTemplate&gt;

			&lt;UseTemplate Name=&quot;WT_G3000_Joystick_Template&quot;&gt;
				&lt;ANIM_NAME_L_R&gt;#AS1000#_Joystick_Range_L_R#SUFFIX_ID#&lt;/ANIM_NAME_L_R&gt;
				&lt;ANIM_NAME_DN_UP&gt;#AS1000#_Joystick_Range_DN_UP#SUFFIX_ID#&lt;/ANIM_NAME_DN_UP&gt;
				&lt;ANIM_NAME_KNOB&gt;#AS1000#_Joystick_Range_Knob#SUFFIX_ID#&lt;/ANIM_NAME_KNOB&gt;
				&lt;ANIM_NAME_PUSH&gt;#AS1000#_Joystick_Range_Push#SUFFIX_ID#&lt;/ANIM_NAME_PUSH&gt;
				&lt;VAR_NAME&gt;#AS1000#_Joystick_Range_#ID#_Interacting&lt;/VAR_NAME&gt;
				&lt;NODE_ID&gt;#AS1000#_Joystick_Range_Knob#SUFFIX_ID#&lt;/NODE_ID&gt;
				&lt;PAN_NODE_ID&gt;#AS1000#_Joystick_Range_Pan#SUFFIX_ID#&lt;/PAN_NODE_ID&gt;
				&lt;HIGHLIGHT_NODE_ID&gt;#AS1000#_Joystick_Range#SUFFIX_ID#&lt;/HIGHLIGHT_NODE_ID&gt;
				&lt;KEY_PREFIX&gt;#RANGE_KEY_PREFIX#&lt;/KEY_PREFIX&gt;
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
			<li>
				ModelBehaviorFile: 
				<a href="../../../../../asobo/glasscockpit/inputs/as1000_inputs/">Asobo\GlassCockpit\Inputs\AS1000_Inputs.xml</a>
			</li>
			<li>
				ModelBehaviorFile: 
				<a href="../../../../../asobo/glasscockpit/as1000/">Asobo\GlassCockpit\AS1000.xml</a>
			</li>
		</ul>
		<h3>Templates</h3>
		<div class="collapsible">Template list</div>
		<div class="collapsibleContent">
			<ol class="minitoc-list">
				<li>
					<a href="#wt_g3000_knob_baro_template">WT_G3000_Knob_Baro_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_knob_course_template">WT_G3000_Knob_Course_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_joystick_template">WT_G3000_Joystick_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_detached_control_panel_template">WT_G3000_Detached_Control_Panel_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_detached_control_panel_subtemplate">WT_G3000_Detached_Control_Panel_SubTemplate </a>
				</li>
			</ol>
		</div>
		<ul>
			<li>
				<h4 id="wt_g3000_knob_baro_template">WT_G3000_Knob_Baro_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_Knob_Baro_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;NODE_ID&gt;AUTOPILOT_Knob_Baro_#ID#&lt;/NODE_ID&gt;
		&lt;PART_ID&gt;AUTOPILOT_Knob_Baro&lt;/PART_ID&gt;
		&lt;KNOB_ID&gt;Baro_#ID#&lt;/KNOB_ID&gt;
		&lt;BTN_ID_EXTERNAL&gt;Baro_#ID#_Sync&lt;/BTN_ID_EXTERNAL&gt;
		&lt;INPUT_EVENT_ID_SOURCE&gt;AUTOPILOT&lt;/INPUT_EVENT_ID_SOURCE&gt;
		&lt;ANIM_NAME&gt;AUTOPILOT_Knob_Baro_#ID#&lt;/ANIM_NAME&gt;
		&lt;WWISE_EVENT_1&gt;autopilot_knob_push_button_on&lt;/WWISE_EVENT_1&gt;
		&lt;WWISE_EVENT_2&gt;autopilot_knob_push_button_off&lt;/WWISE_EVENT_2&gt;
		&lt;COUNT&gt;36&lt;/COUNT&gt;
		&lt;THRESHOLD_X_INPUT&gt;0.05&lt;/THRESHOLD_X_INPUT&gt;
		&lt;THRESHOLD_X_MOUSE&gt;0.01&lt;/THRESHOLD_X_MOUSE&gt;
		&lt;THRESHOLD_INPUT&gt;0.05&lt;/THRESHOLD_INPUT&gt;
		&lt;THRESHOLD_MOUSE&gt;0.01&lt;/THRESHOLD_MOUSE&gt;
		&lt;WWISE_EVENT&gt;autopilot_knob&lt;/WWISE_EVENT&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;ANIM_NAME_KNOB&gt;#ANIM_NAME#&lt;/ANIM_NAME_KNOB&gt;
		&lt;ANIM_NAME_PUSH&gt;AUTOPILOT_Knob_Baro_#ID#_push&lt;/ANIM_NAME_PUSH&gt;
		&lt;BARO_KEY_ID&gt;#ID#&lt;/BARO_KEY_ID&gt;
		&lt;BARO_TT_ID&gt;#ID#&lt;/BARO_TT_ID&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:AS3000_PFD_#BARO_KEY_ID#_BARO_INC) } els{ (&amp;gt;H:AS3000_PFD_#BARO_KEY_ID#_BARO_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
		&lt;PUSH_SET_STATE_EXTERNAL&gt;(&amp;gt;H:AS3000_PFD_#BARO_KEY_ID#_BARO_PUSH)&lt;/PUSH_SET_STATE_EXTERNAL&gt;
		&lt;GET_BARO&gt;(L:WTG3000_PFD_Altimeter_Baro_TT:#BARO_TT_ID#, inHg)&lt;/GET_BARO&gt;
	&lt;/Parameters&gt;
	&lt;Component ID=&quot;#NODE_ID#&quot; Node=&quot;#NODE_ID#&quot;&gt;
		&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Push_Event_Only_Template&quot;&gt;
			&lt;BTN_ID&gt;#BTN_ID_EXTERNAL#&lt;/BTN_ID&gt;
			&lt;EVENT_TYPE&gt;PUSH&lt;/EVENT_TYPE&gt;
			&lt;SET_STATE_EXTERNAL&gt;#PUSH_SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_KNOB_BARO_ACTION_SET&lt;/TT_DESCRIPTION_ID&gt;
			&lt;Condition Valid=&quot;TT_DESCRIPTION_ID_BTN_IS_DYNAMIC&quot;&gt;
				&lt;TT_DESCRIPTION_IS_DYNAMIC&gt;#TT_DESCRIPTION_ID_BTN_IS_DYNAMIC#&lt;/TT_DESCRIPTION_IS_DYNAMIC&gt;
			&lt;/Condition&gt;
		&lt;/UseTemplate&gt;
		&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Knob_Template&quot;&gt;
			&lt;SET_STATE_EXTERNAL&gt;#SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_KNOB_BARO_ACTION&lt;/TT_DESCRIPTION_ID&gt;
			&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_KNOB_BARO_TITLE&lt;/TOOLTIP_TITLE&gt;
			&lt;GET_TT_VALUE_STATE&gt;#GET_BARO# sp0&lt;/GET_TT_VALUE_STATE&gt;
			&lt;FORMAT_VALUE&gt;l0 &amp;apos;%.2fIN&amp;apos; @sprintf&lt;/FORMAT_VALUE&gt;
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
								<li>NODE_ID (using ID)</li>
								<li>PART_ID</li>
								<li>KNOB_ID (using ID)</li>
								<li>BTN_ID_EXTERNAL (using ID)</li>
								<li>INPUT_EVENT_ID_SOURCE</li>
								<li>ANIM_NAME (using ID)</li>
								<li>WWISE_EVENT_1</li>
								<li>WWISE_EVENT_2</li>
								<li>COUNT</li>
								<li>THRESHOLD_X_INPUT</li>
								<li>THRESHOLD_X_MOUSE</li>
								<li>THRESHOLD_INPUT</li>
								<li>THRESHOLD_MOUSE</li>
								<li>WWISE_EVENT</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>ANIM_NAME_KNOB (using ANIM_NAME)</li>
								<li>ANIM_NAME_PUSH (using ID)</li>
								<li>BARO_KEY_ID (using ID)</li>
								<li>BARO_TT_ID (using ID)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>SET_STATE_EXTERNAL (using BARO_KEY_ID)</li>
								<li>PUSH_SET_STATE_EXTERNAL (using BARO_KEY_ID)</li>
								<li>GET_BARO (using BARO_TT_ID)</li>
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
											<p class="mb_params">Condition: Valid(TT_DESCRIPTION_ID_BTN_IS_DYNAMIC)</p>
											<ul>
												
												<li>
													<div>
														<div class="collapsible">Case: True</div>
														<div class="collapsibleContent">
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>TT_DESCRIPTION_IS_DYNAMIC (using TT_DESCRIPTION_ID_BTN_IS_DYNAMIC)</li>
															</ul>
														</div>
													</div>
												</li>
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
												<li>GET_TT_VALUE_STATE (using GET_BARO)</li>
												<li>FORMAT_VALUE</li>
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
				<h4 id="wt_g3000_knob_course_template">WT_G3000_Knob_Course_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_Knob_Course_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;ID&gt;1&lt;/ID&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;NODE_ID&gt;AUTOPILOT_Knob_Course_#ID#&lt;/NODE_ID&gt;
		&lt;PART_ID&gt;AUTOPILOT_Knob_Course&lt;/PART_ID&gt;
		&lt;KNOB_ID&gt;Course_#ID#&lt;/KNOB_ID&gt;
		&lt;BTN_ID_EXTERNAL&gt;Course_#ID#_Sync&lt;/BTN_ID_EXTERNAL&gt;
		&lt;ANIM_NAME&gt;AUTOPILOT_Knob_Course_#ID#&lt;/ANIM_NAME&gt;
		&lt;COUNT&gt;72&lt;/COUNT&gt;
		&lt;THRESHOLD_X_INPUT&gt;0.01&lt;/THRESHOLD_X_INPUT&gt;
		&lt;THRESHOLD_X_MOUSE&gt;0.002&lt;/THRESHOLD_X_MOUSE&gt;
		&lt;THRESHOLD_INPUT&gt;0.01&lt;/THRESHOLD_INPUT&gt;
		&lt;THRESHOLD_MOUSE&gt;0.002&lt;/THRESHOLD_MOUSE&gt;
		&lt;WWISE_EVENT&gt;autopilot_knob_turn&lt;/WWISE_EVENT&gt;
		&lt;WWISE_EVENT_1&gt;autopilot_knob_push_button_on&lt;/WWISE_EVENT_1&gt;
		&lt;WWISE_EVENT_2&gt;autopilot_knob_push_button_off&lt;/WWISE_EVENT_2&gt;
		&lt;INCREMENT&gt;1&lt;/INCREMENT&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;COURSE_KEY_ID&gt;#ID#&lt;/COURSE_KEY_ID&gt;
		&lt;ANIM_NAME_KNOB&gt;#ANIM_NAME#&lt;/ANIM_NAME_KNOB&gt;
		&lt;ANIM_NAME_PUSH&gt;AUTOPILOT_Knob_Course_#ID#_push&lt;/ANIM_NAME_PUSH&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:AS3000_PFD_#COURSE_KEY_ID#_CRS_INC) } els{ (&amp;gt;H:AS3000_PFD_#COURSE_KEY_ID#_CRS_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
		&lt;PUSH_SET_STATE_EXTERNAL&gt;(&amp;gt;H:AS3000_PFD_#COURSE_KEY_ID#_CRS_PUSH)&lt;/PUSH_SET_STATE_EXTERNAL&gt;
		&lt;GET_COURSE&gt;(A:GPS OBS VALUE, degree) (A:NAV OBS:2, degree) (A:NAV OBS:1, degree) 3 (L:WTGarmin_Nav_ActiveNavSource:1) case&lt;/GET_COURSE&gt;
	&lt;/Parameters&gt;
	&lt;Component ID=&quot;#NODE_ID#&quot; Node=&quot;#NODE_ID#&quot;&gt;
		&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Push_Event_Only_Template&quot;&gt;
			&lt;BTN_ID&gt;#BTN_ID_EXTERNAL#&lt;/BTN_ID&gt;
			&lt;EVENT_TYPE&gt;PUSH&lt;/EVENT_TYPE&gt;
			&lt;SET_STATE_EXTERNAL&gt;#PUSH_SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_KNOB_COURSE_ACTION_PUSH&lt;/TT_DESCRIPTION_ID&gt;
		&lt;/UseTemplate&gt;
		&lt;UseTemplate Name=&quot;ASOBO_AUTOPILOT_Knob_Template&quot;&gt;
			&lt;SET_STATE_EXTERNAL&gt;#SET_STATE_EXTERNAL#&lt;/SET_STATE_EXTERNAL&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AUTOPILOT_KNOB_COURSE_ACTION_ADJUST&lt;/TT_DESCRIPTION_ID&gt;
			&lt;TOOLTIP_TITLE&gt;@TT_Package.AUTOPILOT_KNOB_COURSE_TITLE&lt;/TOOLTIP_TITLE&gt;
			&lt;FORMAT_VALUE&gt;l0 &amp;apos;%d°&amp;apos; @sprintf&lt;/FORMAT_VALUE&gt;
			&lt;GET_TT_VALUE_STATE&gt;#GET_COURSE# sp0&lt;/GET_TT_VALUE_STATE&gt;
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
								<li>NODE_ID (using ID)</li>
								<li>PART_ID</li>
								<li>KNOB_ID (using ID)</li>
								<li>BTN_ID_EXTERNAL (using ID)</li>
								<li>ANIM_NAME (using ID)</li>
								<li>COUNT</li>
								<li>THRESHOLD_X_INPUT</li>
								<li>THRESHOLD_X_MOUSE</li>
								<li>THRESHOLD_INPUT</li>
								<li>THRESHOLD_MOUSE</li>
								<li>WWISE_EVENT</li>
								<li>WWISE_EVENT_1</li>
								<li>WWISE_EVENT_2</li>
								<li>INCREMENT</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>COURSE_KEY_ID (using ID)</li>
								<li>ANIM_NAME_KNOB (using ANIM_NAME)</li>
								<li>ANIM_NAME_PUSH (using ID)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>SET_STATE_EXTERNAL (using COURSE_KEY_ID)</li>
								<li>PUSH_SET_STATE_EXTERNAL (using COURSE_KEY_ID)</li>
								<li>GET_COURSE</li>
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
												<li>GET_TT_VALUE_STATE (using GET_COURSE)</li>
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
				<h4 id="wt_g3000_joystick_template">WT_G3000_Joystick_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_Joystick_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;ANIM_NAME_L_R&gt;#AS1000#_Joystick_Range_L_R#SUFFIX_ID#&lt;/ANIM_NAME_L_R&gt;
		&lt;ANIM_NAME_DN_UP&gt;#AS1000#_Joystick_Range_DN_UP#SUFFIX_ID#&lt;/ANIM_NAME_DN_UP&gt;
		&lt;ANIM_NAME_KNOB&gt;#AS1000#_Joystick_Range_Knob#SUFFIX_ID#&lt;/ANIM_NAME_KNOB&gt;
		&lt;ANIM_NAME_PUSH&gt;#AS1000#_Joystick_Range_Push#SUFFIX_ID#&lt;/ANIM_NAME_PUSH&gt;
		&lt;VAR_NAME&gt;#AS1000#_Joystick_Range_#ID#_Interacting&lt;/VAR_NAME&gt;
		&lt;NODE_ID&gt;#AS1000#_Joystick_Range_Knob#SUFFIX_ID#&lt;/NODE_ID&gt;
		&lt;PAN_NODE_ID&gt;#AS1000#_Joystick_Range_Pan#SUFFIX_ID#&lt;/PAN_NODE_ID&gt;
		&lt;THRESHOLD_X_INPUT&gt;0.1&lt;/THRESHOLD_X_INPUT&gt;
		&lt;THRESHOLD_X_MOUSE&gt;0.01&lt;/THRESHOLD_X_MOUSE&gt;
		&lt;THRESHOLD_Y_INPUT&gt;0.1&lt;/THRESHOLD_Y_INPUT&gt;
		&lt;THRESHOLD_Y_MOUSE&gt;0.01&lt;/THRESHOLD_Y_MOUSE&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Override&quot;&gt;
		&lt;KNOB_X_ID&gt;#FUNCTION#_#FUNCTION_ID#_Range_Pan_X&lt;/KNOB_X_ID&gt;
		&lt;KNOB_Y_ID&gt;#FUNCTION#_#FUNCTION_ID#_Range_Pan_Y&lt;/KNOB_Y_ID&gt;
		&lt;KNOB_ZOOM_ID&gt;#FUNCTION#_#FUNCTION_ID#_Range_Zoom&lt;/KNOB_ZOOM_ID&gt;
		&lt;BTN_ID_CURSOR&gt;#FUNCTION#_#FUNCTION_ID#_Range_Cursor&lt;/BTN_ID_CURSOR&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Override&quot;&gt;
		&lt;JOYSTICK_X_CODE_LEFT&gt;1 (&amp;gt;B:AS1000_#KNOB_X_ID#_Left)&lt;/JOYSTICK_X_CODE_LEFT&gt;
		&lt;JOYSTICK_X_CODE_RIGHT&gt;1 (&amp;gt;B:AS1000_#KNOB_X_ID#_Right)&lt;/JOYSTICK_X_CODE_RIGHT&gt;
		&lt;JOYSTICK_Y_CODE_DOWN&gt;1 (&amp;gt;B:AS1000_#KNOB_Y_ID#_Down)&lt;/JOYSTICK_Y_CODE_DOWN&gt;
		&lt;JOYSTICK_Y_CODE_UP&gt;1 (&amp;gt;B:AS1000_#KNOB_Y_ID#_Up)&lt;/JOYSTICK_Y_CODE_UP&gt;
		&lt;WHEEL_UP_CODE&gt;(&amp;gt;B:AS1000_#KNOB_ZOOM_ID#_Out)&lt;/WHEEL_UP_CODE&gt;
		&lt;WHEEL_DOWN_CODE&gt;(&amp;gt;B:AS1000_#KNOB_ZOOM_ID#_In)&lt;/WHEEL_DOWN_CODE&gt;
		&lt;LEFT_SINGLE_CODE_DEFAULT_IM&gt;(&amp;gt;B:AS1000_#BTN_ID_CURSOR#_Push) &lt;/LEFT_SINGLE_CODE_DEFAULT_IM&gt;
	&lt;/Parameters&gt;
	&lt;Component ID=&quot;#NODE_ID#&quot; Node=&quot;#NODE_ID#&quot;&gt;
		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;TOOLTIP_TITLE&gt;@TT_Package.AS1000_PFD_JOYSTICK_RANGE_KNOB_TITLE&lt;/TOOLTIP_TITLE&gt;
			&lt;TOOLTIP_ENTRY_0&gt;AS1000_#KNOB_X_ID#&lt;/TOOLTIP_ENTRY_0&gt;
			&lt;TOOLTIP_ENTRY_1&gt;AS1000_#KNOB_Y_ID#&lt;/TOOLTIP_ENTRY_1&gt;
			&lt;TOOLTIP_ENTRY_2&gt;AS1000_#KNOB_ZOOM_ID#&lt;/TOOLTIP_ENTRY_2&gt;
			&lt;TOOLTIP_ENTRY_3&gt;AS1000_#BTN_ID_CURSOR#&lt;/TOOLTIP_ENTRY_3&gt;
		&lt;/Parameters&gt;
		&lt;UseInputEvent ID=&quot;AS1000&quot;&gt;
			&lt;KNOB_ID&gt;#KNOB_X_ID#&lt;/KNOB_ID&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS570_JOYSTICK_POINTER_ACTION&lt;/TT_DESCRIPTION_ID&gt;
			&lt;TT_ICON&gt;MOVE_AXIS_X&lt;/TT_ICON&gt;
			&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_JOYSTICK_RIGHT) } els{ (&amp;gt;H:#KEY_PREFIX#_JOYSTICK_LEFT) }&lt;/SET_STATE_EXTERNAL&gt;
			&lt;BINDING_INC_0&gt;Right&lt;/BINDING_INC_0&gt;
			&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
			&lt;BINDING_DEC_0&gt;Left&lt;/BINDING_DEC_0&gt;
			&lt;BINDING_DEC_0_PARAM_0&gt;1&lt;/BINDING_DEC_0_PARAM_0&gt;
			&lt;NO_ANIM_VAR_UPDATE&gt;True&lt;/NO_ANIM_VAR_UPDATE&gt;
		&lt;/UseInputEvent&gt;
		&lt;UseInputEvent ID=&quot;AS1000&quot;&gt;
			&lt;KNOB_ID&gt;#KNOB_Y_ID#&lt;/KNOB_ID&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS570_JOYSTICK_POINTER_ACTION&lt;/TT_DESCRIPTION_ID&gt;
			&lt;TT_ICON&gt;MOVE_AXIS_Y&lt;/TT_ICON&gt;
			&lt;TT_INTERACTION&gt;PRIMARY_DOWN+Y_AXIS&lt;/TT_INTERACTION&gt;
			&lt;TT_INTERACTION_LOCKABLE&gt;Y_AXIS&lt;/TT_INTERACTION_LOCKABLE&gt;
			&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_JOYSTICK_UP) } els{ (&amp;gt;H:#KEY_PREFIX#_JOYSTICK_DOWN) }&lt;/SET_STATE_EXTERNAL&gt;
			&lt;BINDING_INC_0&gt;Up&lt;/BINDING_INC_0&gt;
			&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
			&lt;BINDING_DEC_0&gt;Down&lt;/BINDING_DEC_0&gt;
			&lt;BINDING_DEC_0_PARAM_0&gt;1&lt;/BINDING_DEC_0_PARAM_0&gt;
			&lt;NO_ANIM_VAR_UPDATE&gt;True&lt;/NO_ANIM_VAR_UPDATE&gt;
		&lt;/UseInputEvent&gt;
		&lt;UseInputEvent ID=&quot;AS1000&quot;&gt;
			&lt;KNOB_ID&gt;#KNOB_ZOOM_ID#&lt;/KNOB_ID&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS1000_PFD_JOYSTICK_RANGE_KNOB_ACTION&lt;/TT_DESCRIPTION_ID&gt;
			&lt;TT_INTERACTION&gt;PRIMARY_DOWN+INCREASE+DECREASE&lt;/TT_INTERACTION&gt;
			&lt;TT_INTERACTION_LOCKABLE&gt;INCREASE+DECREASE&lt;/TT_INTERACTION_LOCKABLE&gt;
			&lt;SET_STATE_EXTERNAL&gt;p0 0 &amp;gt; if{ (&amp;gt;H:#KEY_PREFIX#_RANGE_INC) } els{ (&amp;gt;H:#KEY_PREFIX#_RANGE_DEC) }&lt;/SET_STATE_EXTERNAL&gt;
			&lt;BINDING_INC_0&gt;Out&lt;/BINDING_INC_0&gt;
			&lt;BINDING_INC_0_PARAM_0&gt;1&lt;/BINDING_INC_0_PARAM_0&gt;
			&lt;BINDING_INC_0_EVENT_ID&gt;G1000_#FUNCTION#_#FUNCTION_ID#_ZOOMOUT_BUTTON&lt;/BINDING_INC_0_EVENT_ID&gt;
			&lt;BINDING_DEC_0&gt;In&lt;/BINDING_DEC_0&gt;
			&lt;BINDING_DEC_0_PARAM_0&gt;1&lt;/BINDING_DEC_0_PARAM_0&gt;
			&lt;BINDING_DEC_0_EVENT_ID&gt;G1000_#FUNCTION#_#FUNCTION_ID#_ZOOMIN_BUTTON&lt;/BINDING_DEC_0_EVENT_ID&gt;
		&lt;/UseInputEvent&gt;
		&lt;UseTemplate Name=&quot;ASOBO_AS1000_Push_Event_Only_Template&quot;&gt;
			&lt;BTN_ID&gt;#BTN_ID_CURSOR#&lt;/BTN_ID&gt;
			&lt;TT_DESCRIPTION_ID&gt;@TT_Package.AS1000_PFD_JOYSTICK_RANGE_KNOB_ACTION_SET&lt;/TT_DESCRIPTION_ID&gt;
			&lt;SET_STATE_EXTERNAL&gt;(&amp;gt;H:#KEY_PREFIX#_JOYSTICK_PUSH)&lt;/SET_STATE_EXTERNAL&gt;
			&lt;BINDING_INC_0_EVENT_ID&gt;G1000_#FUNCTION#_#FUNCTION_ID#_CURSOR_BUTTON&lt;/BINDING_INC_0_EVENT_ID&gt;
			&lt;TT_VALUE&gt;(L:WTG3000_#FUNCTION#_MapShowCursor:#FUNCTION_ID#) if{ @TT_On } els{ @TT_Off }&lt;/TT_VALUE&gt;
			&lt;TT_VALUE_IS_DYNAMIC&gt;True&lt;/TT_VALUE_IS_DYNAMIC&gt;
		&lt;/UseTemplate&gt;
		&lt;UseTemplate Name=&quot;ASOBO_GT_Joystick_Interaction_Knob&quot;&gt;
			&lt;UPDATE_FREQUENCY&gt;20&lt;/UPDATE_FREQUENCY&gt;
			&lt;ADDITIONAL_EVENT_HANDLING&gt;(M:Event) &amp;apos;LeftSingle&amp;apos; &amp;apos;RightSingle&amp;apos; (M:InputType) 1 == ? scmi 0 == if{ (&amp;gt;B:AS1000_#BTN_ID_CURSOR#_Push) quit }&lt;/ADDITIONAL_EVENT_HANDLING&gt;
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
								<li>ANIM_NAME_L_R (using AS1000, SUFFIX_ID)</li>
								<li>ANIM_NAME_DN_UP (using AS1000, SUFFIX_ID)</li>
								<li>ANIM_NAME_KNOB (using AS1000, SUFFIX_ID)</li>
								<li>ANIM_NAME_PUSH (using AS1000, SUFFIX_ID)</li>
								<li>VAR_NAME (using AS1000, ID)</li>
								<li>NODE_ID (using AS1000, SUFFIX_ID)</li>
								<li>PAN_NODE_ID (using AS1000, SUFFIX_ID)</li>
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
								<li>KNOB_X_ID (using FUNCTION, FUNCTION_ID)</li>
								<li>KNOB_Y_ID (using FUNCTION, FUNCTION_ID)</li>
								<li>KNOB_ZOOM_ID (using FUNCTION, FUNCTION_ID)</li>
								<li>BTN_ID_CURSOR (using FUNCTION, FUNCTION_ID)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersOverride">Override</span>
						<div>
							<p class="mb_params">Parameters set:</p>
							<ul>
								<li>JOYSTICK_X_CODE_LEFT (using KNOB_X_ID)</li>
								<li>JOYSTICK_X_CODE_RIGHT (using KNOB_X_ID)</li>
								<li>JOYSTICK_Y_CODE_DOWN (using KNOB_Y_ID)</li>
								<li>JOYSTICK_Y_CODE_UP (using KNOB_Y_ID)</li>
								<li>WHEEL_UP_CODE (using KNOB_ZOOM_ID)</li>
								<li>WHEEL_DOWN_CODE (using KNOB_ZOOM_ID)</li>
								<li>LEFT_SINGLE_CODE_DEFAULT_IM (using BTN_ID_CURSOR)</li>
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
									<li>TOOLTIP_ENTRY_0 (using KNOB_X_ID)</li>
									<li>TOOLTIP_ENTRY_1 (using KNOB_Y_ID)</li>
									<li>TOOLTIP_ENTRY_2 (using KNOB_ZOOM_ID)</li>
									<li>TOOLTIP_ENTRY_3 (using BTN_ID_CURSOR)</li>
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
									<li>BINDING_INC_0_EVENT_ID (using FUNCTION, FUNCTION_ID)</li>
									<li>BINDING_DEC_0_EVENT_ID (using FUNCTION, FUNCTION_ID)</li>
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
												<li>BINDING_INC_0_EVENT_ID (using FUNCTION, FUNCTION_ID)</li>
												<li>TT_VALUE (using FUNCTION, FUNCTION_ID)</li>
												<li>TT_VALUE_IS_DYNAMIC</li>
											</ul>
										</div>
									</li>
									<li>
										<span>ASOBO_GT_Joystick_Interaction_Knob</span>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>UPDATE_FREQUENCY</li>
												<li>ADDITIONAL_EVENT_HANDLING (using BTN_ID_CURSOR)</li>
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
				<h4 id="wt_g3000_detached_control_panel_template">WT_G3000_Detached_Control_Panel_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_Detached_Control_Panel_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;AS1000&gt;AS1000&lt;/AS1000&gt;
		&lt;DISPLAY&gt;PFD&lt;/DISPLAY&gt;
		&lt;ID&gt;1&lt;/ID&gt;
		&lt;MIN_EMISSIVE_PERCENT&gt;0.02&lt;/MIN_EMISSIVE_PERCENT&gt;
		&lt;MAX_EMISSIVE_PERCENT&gt;1&lt;/MAX_EMISSIVE_PERCENT&gt;
		&lt;POTENTIOMETER&gt;30&lt;/POTENTIOMETER&gt;
		&lt;LIGHT_DIMMING_SCALE&gt;0.3&lt;/LIGHT_DIMMING_SCALE&gt;
		&lt;ANIM_NEVER_FAILS/&gt;
	&lt;/Parameters&gt;
	&lt;UseTemplate Name=&quot;ASOBO_GT_Helper_Suffix_ID_Appender&quot;&gt;
		&lt;TEMPLATE_TO_CALL&gt;WT_G3000_Detached_Control_Panel_SubTemplate&lt;/TEMPLATE_TO_CALL&gt;
		&lt;Switch&gt;
			&lt;Case Check=&quot;SIMVAR_POWER_SETTING&quot;&gt;
				&lt;GET_POTENTIOMETER&gt;(A:#SIMVAR_POWER_SETTING#, Percent over 100)&lt;/GET_POTENTIOMETER&gt;
			&lt;/Case&gt;
			&lt;Default&gt;
				&lt;GET_POTENTIOMETER&gt;(A:LIGHT POTENTIOMETER:#POTENTIOMETER#, Percent over 100)&lt;/GET_POTENTIOMETER&gt;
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
								<li>AS1000</li>
								<li>DISPLAY</li>
								<li>ID</li>
								<li>MIN_EMISSIVE_PERCENT</li>
								<li>MAX_EMISSIVE_PERCENT</li>
								<li>POTENTIOMETER</li>
								<li>LIGHT_DIMMING_SCALE</li>
								<li>ANIM_NEVER_FAILS</li>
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
								<p class="mb_params">Condition: Switch</p>
								<ul>
									
									<li>
										<div>
											<div class="collapsible">Case: Check(SIMVAR_POWER_SETTING)</div>
											<div class="collapsibleContent">
												<p class="mb_params">Parameters read:</p>
												<ul>
													<li>SIMVAR_POWER_SETTING</li>
												</ul>
												<p class="mb_params">Parameters set:</p>
												<ul>
													<li>GET_POTENTIOMETER (using SIMVAR_POWER_SETTING)</li>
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
													<li>GET_POTENTIOMETER (using POTENTIOMETER)</li>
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
				<h4 id="wt_g3000_detached_control_panel_subtemplate">WT_G3000_Detached_Control_Panel_SubTemplate</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_Detached_Control_Panel_SubTemplate&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;KEY_PREFIX&gt;#AS1000#_#DISPLAY#&lt;/KEY_PREFIX&gt;
		&lt;Condition Check=&quot;CIRCUIT_ID&quot;&gt;
			&lt;True&gt;
				&lt;FAILURE&gt;(A:CIRCUIT ON:#CIRCUIT_ID#, Bool)&lt;/FAILURE&gt;
			&lt;/True&gt;
			&lt;False&gt;
				&lt;FAILURE&gt;(A:CIRCUIT GENERAL PANEL ON, Bool)&lt;/FAILURE&gt;
			&lt;/False&gt;
		&lt;/Condition&gt;
		&lt;EMISSIVE_CODE&gt;#GET_POTENTIOMETER# #LIGHT_DIMMING_SCALE# * #MAX_EMISSIVE_PERCENT# #MIN_EMISSIVE_PERCENT# - * #MIN_EMISSIVE_PERCENT# +&lt;/EMISSIVE_CODE&gt;
		&lt;FUNCTION&gt;Control_Panel&lt;/FUNCTION&gt;
		&lt;FUNCTION_ID&gt;#ID#&lt;/FUNCTION_ID&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;RANGE_KEY_PREFIX&gt;#KEY_PREFIX#&lt;/RANGE_KEY_PREFIX&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Override&quot;&gt;
		&lt;Condition Valid=&quot;INCLUDE_DISPLAY_NAME_IN_NODE_ID&quot;&gt;
			&lt;AS1000&gt;#AS1000#_#DISPLAY#&lt;/AS1000&gt;
		&lt;/Condition&gt;
	&lt;/Parameters&gt;
	&lt;Component ID=&quot;#AS1000#_Control_Panel_#ID#&quot;&gt;
		&lt;UseTemplate Name=&quot;WT_G3000_Knob_Baro_Template&quot;&gt;
			&lt;NODE_ID&gt;#AS1000#_Knob_Baro_#ID#&lt;/NODE_ID&gt;
			&lt;ANIM_NAME_KNOB&gt;#AS1000#_Knob_Baro_#ID#&lt;/ANIM_NAME_KNOB&gt;
			&lt;ANIM_NAME_PUSH&gt;#AS1000#_Knob_Baro_Push_#ID#&lt;/ANIM_NAME_PUSH&gt;
			&lt;PART_ID&gt;#AS1000#_Knob_Baro_#ID#&lt;/PART_ID&gt;
			&lt;KNOB_ID&gt;#FUNCTION#_#ID#_Baro&lt;/KNOB_ID&gt;
			&lt;BTN_ID_EXTERNAL&gt;#FUNCTION#_#ID#_Baro_Sync&lt;/BTN_ID_EXTERNAL&gt;
		&lt;/UseTemplate&gt;
		&lt;UseTemplate Name=&quot;ASOBO_AS1000_Common_Buttons_Template&quot;&gt;
			&lt;NO_MENU&gt;True&lt;/NO_MENU&gt;
			&lt;NO_DISPLAY_IN_NODE_ID&gt;True&lt;/NO_DISPLAY_IN_NODE_ID&gt;
			&lt;IS_INOP&gt;True&lt;/IS_INOP&gt;
		&lt;/UseTemplate&gt;
		&lt;UseTemplate Name=&quot;WT_G3000_Joystick_Template&quot;&gt;
			&lt;ANIM_NAME_L_R&gt;#AS1000#_Joystick_Range_L_R#SUFFIX_ID#&lt;/ANIM_NAME_L_R&gt;
			&lt;ANIM_NAME_DN_UP&gt;#AS1000#_Joystick_Range_DN_UP#SUFFIX_ID#&lt;/ANIM_NAME_DN_UP&gt;
			&lt;ANIM_NAME_KNOB&gt;#AS1000#_Joystick_Range_Knob#SUFFIX_ID#&lt;/ANIM_NAME_KNOB&gt;
			&lt;ANIM_NAME_PUSH&gt;#AS1000#_Joystick_Range_Push#SUFFIX_ID#&lt;/ANIM_NAME_PUSH&gt;
			&lt;VAR_NAME&gt;#AS1000#_Joystick_Range_#ID#_Interacting&lt;/VAR_NAME&gt;
			&lt;NODE_ID&gt;#AS1000#_Joystick_Range_Knob#SUFFIX_ID#&lt;/NODE_ID&gt;
			&lt;PAN_NODE_ID&gt;#AS1000#_Joystick_Range_Pan#SUFFIX_ID#&lt;/PAN_NODE_ID&gt;
			&lt;HIGHLIGHT_NODE_ID&gt;#AS1000#_Joystick_Range#SUFFIX_ID#&lt;/HIGHLIGHT_NODE_ID&gt;
			&lt;KEY_PREFIX&gt;#RANGE_KEY_PREFIX#&lt;/KEY_PREFIX&gt;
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
								<li>KEY_PREFIX (using AS1000, DISPLAY)</li>
								<li>EMISSIVE_CODE (using GET_POTENTIOMETER, LIGHT_DIMMING_SCALE, MAX_EMISSIVE_PERCENT, MIN_EMISSIVE_PERCENT)</li>
								<li>FUNCTION</li>
								<li>FUNCTION_ID (using ID)</li>
							</ul>
							<p class="mb_params">Condition: Check(CIRCUIT_ID)</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: True</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>FAILURE (using CIRCUIT_ID)</li>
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
												<li>FAILURE</li>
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
								<li>RANGE_KEY_PREFIX (using KEY_PREFIX)</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersOverride">Override</span>
						<div>
							<p class="mb_params">Condition: Valid(INCLUDE_DISPLAY_NAME_IN_NODE_ID)</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: True</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>AS1000 (using AS1000, DISPLAY)</li>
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
						<li>AS1000</li>
						<li>ID</li>
					</ul>
					<p class="mb_params">Components:</p>
					<ul>
						<li>
							<span>#AS1000#_Control_Panel_#ID#</span>
							<div>
								<p> </p>
<p class="mb_params">Templates used:</p>
								<ul>
									<li>
										<a href="#wt_g3000_knob_baro_template">WT_G3000_Knob_Baro_Template</a>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>NODE_ID (using AS1000, ID)</li>
												<li>ANIM_NAME_KNOB (using AS1000, ID)</li>
												<li>ANIM_NAME_PUSH (using AS1000, ID)</li>
												<li>PART_ID (using AS1000, ID)</li>
												<li>KNOB_ID (using FUNCTION, ID)</li>
												<li>BTN_ID_EXTERNAL (using FUNCTION, ID)</li>
											</ul>
										</div>
									</li>
									<li>
										<span>ASOBO_AS1000_Common_Buttons_Template</span>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>NO_MENU</li>
												<li>NO_DISPLAY_IN_NODE_ID</li>
												<li>IS_INOP</li>
											</ul>
										</div>
									</li>
									<li>
										<a href="#wt_g3000_joystick_template">WT_G3000_Joystick_Template</a>
										<div>
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>ANIM_NAME_L_R (using AS1000, SUFFIX_ID)</li>
												<li>ANIM_NAME_DN_UP (using AS1000, SUFFIX_ID)</li>
												<li>ANIM_NAME_KNOB (using AS1000, SUFFIX_ID)</li>
												<li>ANIM_NAME_PUSH (using AS1000, SUFFIX_ID)</li>
												<li>VAR_NAME (using AS1000, ID)</li>
												<li>NODE_ID (using AS1000, SUFFIX_ID)</li>
												<li>PAN_NODE_ID (using AS1000, SUFFIX_ID)</li>
												<li>HIGHLIGHT_NODE_ID (using AS1000, SUFFIX_ID)</li>
												<li>KEY_PREFIX (using RANGE_KEY_PREFIX)</li>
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

