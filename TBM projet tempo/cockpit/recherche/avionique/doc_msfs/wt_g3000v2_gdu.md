# GDU<no value>
<a href="..\..\..\..\..\template-explorer\" class="link_back_header">[Go back to index]</a>
		<h2 id="top">WorkingTitle\GlassCockpit\G3000v2\BehaviorsV1\GDU.xml</h2>
		<div class="collapsible">Source XML</div>
		<div class="xmlSource collapsibleContent">&lt;ModelBehaviors&gt;
	&lt;Include ModelBehaviorFile=&quot;Asobo\Generic.xml&quot;/&gt;
	&lt;Include ModelBehaviorFile=&quot;Asobo\GlassCockpit\AS3000.xml&quot;/&gt;
	&lt;Include ModelBehaviorFile=&quot;Asobo\GlassCockpit\Inputs\AS1000_Inputs.xml&quot;/&gt;
	&lt;Include RelativeFile=&quot;Common.xml&quot;/&gt;

	&lt;ParametersFn Name=&quot;G3000_PFD_Backlight_Var&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;RETURN_TYPE_PARAM_NAME&gt;BACKLIGHT_VAR_TYPE&lt;/RETURN_TYPE_PARAM_NAME&gt;
			&lt;RETURN_NAME_PARAM_NAME&gt;BACKLIGHT_VAR_NAME&lt;/RETURN_NAME_PARAM_NAME&gt;
			&lt;ID&gt;1&lt;/ID&gt;
		&lt;/Parameters&gt;
		&lt;ReturnParameters&gt;
			&lt;#RETURN_TYPE_PARAM_NAME#&gt;L:1&lt;/#RETURN_TYPE_PARAM_NAME#&gt;
			&lt;#RETURN_NAME_PARAM_NAME#&gt;WTG3000_Pfd_Backlight_#ID#&lt;/#RETURN_NAME_PARAM_NAME#&gt;
		&lt;/ReturnParameters&gt;
	&lt;/ParametersFn&gt;

	&lt;ParametersFn Name=&quot;G3000_MFD_Backlight_Var&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;RETURN_TYPE_PARAM_NAME&gt;BACKLIGHT_VAR_TYPE&lt;/RETURN_TYPE_PARAM_NAME&gt;
			&lt;RETURN_NAME_PARAM_NAME&gt;BACKLIGHT_VAR_NAME&lt;/RETURN_NAME_PARAM_NAME&gt;
		&lt;/Parameters&gt;
		&lt;ReturnParameters&gt;
			&lt;#RETURN_TYPE_PARAM_NAME#&gt;L:1&lt;/#RETURN_TYPE_PARAM_NAME#&gt;
			&lt;#RETURN_NAME_PARAM_NAME#&gt;WTG3000_Mfd_Backlight_1&lt;/#RETURN_NAME_PARAM_NAME#&gt;
		&lt;/ReturnParameters&gt;
	&lt;/ParametersFn&gt;

	&lt;Template Name=&quot;WT_G3000_PFD_Template&quot;&gt;
		&lt;UseTemplate Name=&quot;WT_G3000_GDU_Template&quot;&gt;
			&lt;DISPLAY&gt;PFD&lt;/DISPLAY&gt;
		&lt;/UseTemplate&gt;
	&lt;/Template&gt;

	&lt;Template Name=&quot;WT_G3000_MFD_Template&quot;&gt;
		&lt;UseTemplate Name=&quot;WT_G3000_GDU_Template&quot;&gt;
			&lt;DISPLAY&gt;MFD&lt;/DISPLAY&gt;
		&lt;/UseTemplate&gt;
	&lt;/Template&gt;

	&lt;Template Name=&quot;WT_G3000_GDU_Template&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;ID&gt;1&lt;/ID&gt;
		&lt;/Parameters&gt;

		&lt;UseTemplate Name=&quot;ASOBO_GT_Helper_Suffix_ID_Appender&quot;&gt;
			&lt;TEMPLATE_TO_CALL&gt;WT_G3000_GDU_SubTemplate&lt;/TEMPLATE_TO_CALL&gt;
		&lt;/UseTemplate&gt;
	&lt;/Template&gt;

	&lt;Template Name=&quot;WT_G3000_GDU_SubTemplate&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;AS3000&gt;AS3000&lt;/AS3000&gt;

			&lt;Switch Param=&quot;DISPLAY&quot;&gt;
				&lt;Case Value=&quot;PFD&quot;&gt;
					&lt;Switch Param=&quot;ID&quot;&gt;
						&lt;Case Value=&quot;1&quot;&gt;
							&lt;DISPLAY_POS&gt;L&lt;/DISPLAY_POS&gt;
						&lt;/Case&gt;
						&lt;Case Value=&quot;2&quot;&gt;
							&lt;DISPLAY_POS&gt;R&lt;/DISPLAY_POS&gt;
						&lt;/Case&gt;
					&lt;/Switch&gt;
					&lt;DISPLAY_ID&gt;#DISPLAY#_#ID#&lt;/DISPLAY_ID&gt;
				&lt;/Case&gt;
				&lt;Case Value=&quot;MFD&quot;&gt;
					&lt;DISPLAY_POS&gt;M&lt;/DISPLAY_POS&gt;
					&lt;DISPLAY_ID&gt;#DISPLAY#&lt;/DISPLAY_ID&gt;
				&lt;/Case&gt;
			&lt;/Switch&gt;
		&lt;/Parameters&gt;

		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;UseParametersFn Name=&quot;G3000_#DISPLAY#_Backlight_Var&quot;&gt;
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
			&lt;SCREEN_NODE_ID&gt;AS1000_#DISPLAY_ID#&lt;/SCREEN_NODE_ID&gt;
			&lt;UseParametersFn Name=&quot;G3000_Emissive_Power_Curve&quot;&gt;
				&lt;PREFIX&gt;SCREEN&lt;/PREFIX&gt;
			&lt;/UseParametersFn&gt;
		&lt;/Parameters&gt;

		&lt;Condition Check=&quot;NO_SOFTKEYS&quot;&gt;
			&lt;False&gt;
				&lt;Component ID=&quot;#AS3000#_Softkeys_#DISPLAY_ID#&quot;&gt;
					&lt;Parameters Type=&quot;Default&quot;&gt;
						&lt;Condition Check=&quot;CIRCUIT_ID&quot;&gt;
							&lt;True&gt;
								&lt;SOFTKEY_FAILURE&gt;(A:CIRCUIT ON:#CIRCUIT_ID#, Bool)&lt;/SOFTKEY_FAILURE&gt;
							&lt;/True&gt;
							&lt;False&gt;
								&lt;SOFTKEY_FAILURE&gt;(A:CIRCUIT GENERAL PANEL ON, Bool)&lt;/SOFTKEY_FAILURE&gt;
							&lt;/False&gt;
						&lt;/Condition&gt;

						&lt;SOFTKEY_EMISSIVE_MIN&gt;#EMISSIVE_MIN#&lt;/SOFTKEY_EMISSIVE_MIN&gt;
						&lt;SOFTKEY_EMISSIVE_MAX&gt;#EMISSIVE_MAX#&lt;/SOFTKEY_EMISSIVE_MAX&gt;
						&lt;SOFTKEY_EMISSIVE_GAMMA&gt;#EMISSIVE_GAMMA#&lt;/SOFTKEY_EMISSIVE_GAMMA&gt;
						&lt;SOFTKEY_EMISSIVE_INPUT&gt;#EMISSIVE_INPUT#&lt;/SOFTKEY_EMISSIVE_INPUT&gt;
					&lt;/Parameters&gt;

					&lt;Parameters Type=&quot;Default&quot;&gt;
						&lt;UseParametersFn Name=&quot;G3000_Emissive_Power_Curve&quot;&gt;
							&lt;PREFIX&gt;SOFTKEY&lt;/PREFIX&gt;
						&lt;/UseParametersFn&gt;
					&lt;/Parameters&gt;

					&lt;Parameters Type=&quot;Override&quot;&gt;
						&lt;EMISSIVE_CODE&gt;#SOFTKEY_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
						&lt;FAILURE&gt;#SOFTKEY_FAILURE#&lt;/FAILURE&gt;
					&lt;/Parameters&gt;

					&lt;Loop&gt;
						&lt;Setup&gt;
							&lt;Param&gt;KEY_ID&lt;/Param&gt;
							&lt;From&gt;1&lt;/From&gt;
							&lt;Inc&gt;1&lt;/Inc&gt;
							&lt;To&gt;12&lt;/To&gt;
						&lt;/Setup&gt;
						&lt;Do&gt;
							&lt;UseTemplate Name=&quot;ASOBO_AS3000_Softkey_Template&quot;/&gt;
						&lt;/Do&gt;
					&lt;/Loop&gt;
				&lt;/Component&gt;
			&lt;/False&gt;
		&lt;/Condition&gt;

		&lt;UseTemplate Name=&quot;ASOBO_AS3000_Screen_Template&quot;&gt;
			&lt;SCREEN_EMISSIVE_CODE&gt;#SCREEN_EMISSIVE_CODE#&lt;/SCREEN_EMISSIVE_CODE&gt;
		&lt;/UseTemplate&gt;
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
					<a href="#wt_g3000_pfd_template">WT_G3000_PFD_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_mfd_template">WT_G3000_MFD_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_gdu_template">WT_G3000_GDU_Template </a>
				</li>
				<li>
					<a href="#wt_g3000_gdu_subtemplate">WT_G3000_GDU_SubTemplate </a>
				</li>
			</ol>
		</div>
		<ul>
			<li>
				<h4 id="wt_g3000_pfd_template">WT_G3000_PFD_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_PFD_Template&quot;&gt;
	&lt;UseTemplate Name=&quot;WT_G3000_GDU_Template&quot;&gt;
		&lt;DISPLAY&gt;PFD&lt;/DISPLAY&gt;
	&lt;/UseTemplate&gt;
&lt;/Template&gt;
</div>
				<div>
					<p> </p>
<p class="mb_params">Templates used:</p>
					<ul>
						<li>
							<a href="#wt_g3000_gdu_template">WT_G3000_GDU_Template</a>
							<div>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>DISPLAY</li>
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
				<h4 id="wt_g3000_mfd_template">WT_G3000_MFD_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_MFD_Template&quot;&gt;
	&lt;UseTemplate Name=&quot;WT_G3000_GDU_Template&quot;&gt;
		&lt;DISPLAY&gt;MFD&lt;/DISPLAY&gt;
	&lt;/UseTemplate&gt;
&lt;/Template&gt;
</div>
				<div>
					<p> </p>
<p class="mb_params">Templates used:</p>
					<ul>
						<li>
							<a href="#wt_g3000_gdu_template">WT_G3000_GDU_Template</a>
							<div>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>DISPLAY</li>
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
				<h4 id="wt_g3000_gdu_template">WT_G3000_GDU_Template</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_GDU_Template&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;ID&gt;1&lt;/ID&gt;
	&lt;/Parameters&gt;
	&lt;UseTemplate Name=&quot;ASOBO_GT_Helper_Suffix_ID_Appender&quot;&gt;
		&lt;TEMPLATE_TO_CALL&gt;WT_G3000_GDU_SubTemplate&lt;/TEMPLATE_TO_CALL&gt;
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
				<h4 id="wt_g3000_gdu_subtemplate">WT_G3000_GDU_SubTemplate</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;Template Name=&quot;WT_G3000_GDU_SubTemplate&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;AS3000&gt;AS3000&lt;/AS3000&gt;
		&lt;Switch Param=&quot;DISPLAY&quot;&gt;
			&lt;Case Value=&quot;PFD&quot;&gt;
				&lt;Switch Param=&quot;ID&quot;&gt;
					&lt;Case Value=&quot;1&quot;&gt;
						&lt;DISPLAY_POS&gt;L&lt;/DISPLAY_POS&gt;
					&lt;/Case&gt;
					&lt;Case Value=&quot;2&quot;&gt;
						&lt;DISPLAY_POS&gt;R&lt;/DISPLAY_POS&gt;
					&lt;/Case&gt;
				&lt;/Switch&gt;
				&lt;DISPLAY_ID&gt;#DISPLAY#_#ID#&lt;/DISPLAY_ID&gt;
			&lt;/Case&gt;
			&lt;Case Value=&quot;MFD&quot;&gt;
				&lt;DISPLAY_POS&gt;M&lt;/DISPLAY_POS&gt;
				&lt;DISPLAY_ID&gt;#DISPLAY#&lt;/DISPLAY_ID&gt;
			&lt;/Case&gt;
		&lt;/Switch&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Override&quot;&gt;
		&lt;UseParametersFn Name=&quot;G3000_#DISPLAY#_Backlight_Var&quot;/&gt;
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
		&lt;SCREEN_NODE_ID&gt;AS1000_#DISPLAY_ID#&lt;/SCREEN_NODE_ID&gt;
		&lt;UseParametersFn Name=&quot;G3000_Emissive_Power_Curve&quot;&gt;
			&lt;PREFIX&gt;SCREEN&lt;/PREFIX&gt;
		&lt;/UseParametersFn&gt;
	&lt;/Parameters&gt;
	&lt;Condition Check=&quot;NO_SOFTKEYS&quot;&gt;
		&lt;False&gt;
			&lt;Component ID=&quot;#AS3000#_Softkeys_#DISPLAY_ID#&quot;&gt;
				&lt;Parameters Type=&quot;Default&quot;&gt;
					&lt;Condition Check=&quot;CIRCUIT_ID&quot;&gt;
						&lt;True&gt;
							&lt;SOFTKEY_FAILURE&gt;(A:CIRCUIT ON:#CIRCUIT_ID#, Bool)&lt;/SOFTKEY_FAILURE&gt;
						&lt;/True&gt;
						&lt;False&gt;
							&lt;SOFTKEY_FAILURE&gt;(A:CIRCUIT GENERAL PANEL ON, Bool)&lt;/SOFTKEY_FAILURE&gt;
						&lt;/False&gt;
					&lt;/Condition&gt;
					&lt;SOFTKEY_EMISSIVE_MIN&gt;#EMISSIVE_MIN#&lt;/SOFTKEY_EMISSIVE_MIN&gt;
					&lt;SOFTKEY_EMISSIVE_MAX&gt;#EMISSIVE_MAX#&lt;/SOFTKEY_EMISSIVE_MAX&gt;
					&lt;SOFTKEY_EMISSIVE_GAMMA&gt;#EMISSIVE_GAMMA#&lt;/SOFTKEY_EMISSIVE_GAMMA&gt;
					&lt;SOFTKEY_EMISSIVE_INPUT&gt;#EMISSIVE_INPUT#&lt;/SOFTKEY_EMISSIVE_INPUT&gt;
				&lt;/Parameters&gt;
				&lt;Parameters Type=&quot;Default&quot;&gt;
					&lt;UseParametersFn Name=&quot;G3000_Emissive_Power_Curve&quot;&gt;
						&lt;PREFIX&gt;SOFTKEY&lt;/PREFIX&gt;
					&lt;/UseParametersFn&gt;
				&lt;/Parameters&gt;
				&lt;Parameters Type=&quot;Override&quot;&gt;
					&lt;EMISSIVE_CODE&gt;#SOFTKEY_EMISSIVE_CODE#&lt;/EMISSIVE_CODE&gt;
					&lt;FAILURE&gt;#SOFTKEY_FAILURE#&lt;/FAILURE&gt;
				&lt;/Parameters&gt;
				&lt;Loop&gt;
					&lt;Setup&gt;
						&lt;Param&gt;KEY_ID&lt;/Param&gt;
						&lt;From&gt;1&lt;/From&gt;
						&lt;Inc&gt;1&lt;/Inc&gt;
						&lt;To&gt;12&lt;/To&gt;
					&lt;/Setup&gt;
					&lt;Do&gt;
						&lt;UseTemplate Name=&quot;ASOBO_AS3000_Softkey_Template&quot;/&gt;
					&lt;/Do&gt;
				&lt;/Loop&gt;
			&lt;/Component&gt;
		&lt;/False&gt;
	&lt;/Condition&gt;
	&lt;UseTemplate Name=&quot;ASOBO_AS3000_Screen_Template&quot;&gt;
		&lt;SCREEN_EMISSIVE_CODE&gt;#SCREEN_EMISSIVE_CODE#&lt;/SCREEN_EMISSIVE_CODE&gt;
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
								<li>AS3000</li>
							</ul>
							<p class="mb_params">Condition: Switch(DISPLAY)</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: PFD</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>DISPLAY_ID (using DISPLAY, ID)</li>
											</ul>
											<p class="mb_params">Condition: Switch(ID)</p>
											<ul>
												
												<li>
													<div>
														<div class="collapsible">Case: 1</div>
														<div class="collapsibleContent">
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>DISPLAY_POS</li>
															</ul>
														</div>
													</div>
												</li>
												<li>
													<div>
														<div class="collapsible">Case: 2</div>
														<div class="collapsibleContent">
															<p class="mb_params">Parameters set:</p>
															<ul>
																<li>DISPLAY_POS</li>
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
										<div class="collapsible">Case: MFD</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>DISPLAY_POS</li>
												<li>DISPLAY_ID (using DISPLAY)</li>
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
							<p class="mb_params">Parameters read:</p>
							<ul>
								<li>DISPLAY</li>
							</ul>
							<p class="mb_params">ParametersFn used:</p>
							<ul>
								<li>
									<span>G3000_#DISPLAY#_Backlight_Var</span>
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
								<li>SCREEN_NODE_ID (using DISPLAY_ID)</li>
							</ul>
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
							</ul>
						</div>
					</li>
				</ul>
				<div>
					<p> </p>
<p class="mb_params">Templates used:</p>
					<ul>
						<li>
							<span>ASOBO_AS3000_Screen_Template</span>
							<div>
								<p class="mb_params">Parameters set:</p>
								<ul>
									<li>SCREEN_EMISSIVE_CODE (using SCREEN_EMISSIVE_CODE)</li>
								</ul>
							</div>
						</li>
					</ul>
					<p class="mb_params">Condition: Check(NO_SOFTKEYS)</p>
					<ul>
						
						<li>
							<div>
								<div class="collapsible">Case: False</div>
								<div class="collapsibleContent">
									<p class="mb_params">Parameters read:</p>
									<ul>
										<li>AS3000</li>
										<li>DISPLAY_ID</li>
									</ul>
									<p class="mb_params">Components:</p>
									<ul>
										<li>
											<span>#AS3000#_Softkeys_#DISPLAY_ID#</span>
											<div>
												<p class="mb_params">Parameters set:</p>
												<ul>
													<li>SOFTKEY_EMISSIVE_MIN (using EMISSIVE_MIN)</li>
													<li>SOFTKEY_EMISSIVE_MAX (using EMISSIVE_MAX)</li>
													<li>SOFTKEY_EMISSIVE_GAMMA (using EMISSIVE_GAMMA)</li>
													<li>SOFTKEY_EMISSIVE_INPUT (using EMISSIVE_INPUT)</li>
													<li>EMISSIVE_CODE (using SOFTKEY_EMISSIVE_CODE)</li>
													<li>FAILURE (using SOFTKEY_FAILURE)</li>
													<li>KEY_ID</li>
												</ul>
												<p> </p>
<p class="mb_params">Templates used:</p>
												<ul>
													<li>
														<span>ASOBO_AS3000_Softkey_Template</span>
													</li>
												</ul>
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
												</ul>
												<p class="mb_params">Condition: Check(CIRCUIT_ID)</p>
												<ul>
													
													<li>
														<div>
															<div class="collapsible">Case: True</div>
															<div class="collapsibleContent">
																<p class="mb_params">Parameters set:</p>
																<ul>
																	<li>SOFTKEY_FAILURE (using CIRCUIT_ID)</li>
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
																	<li>SOFTKEY_FAILURE</li>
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
				<h4 id="g3000_pfd_backlight_var">G3000_PFD_Backlight_Var</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;ParametersFn Name=&quot;G3000_PFD_Backlight_Var&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;RETURN_TYPE_PARAM_NAME&gt;BACKLIGHT_VAR_TYPE&lt;/RETURN_TYPE_PARAM_NAME&gt;
		&lt;RETURN_NAME_PARAM_NAME&gt;BACKLIGHT_VAR_NAME&lt;/RETURN_NAME_PARAM_NAME&gt;
		&lt;ID&gt;1&lt;/ID&gt;
	&lt;/Parameters&gt;
	&lt;ReturnParameters&gt;
		&lt;#RETURN_TYPE_PARAM_NAME#&gt;L:1&lt;/#RETURN_TYPE_PARAM_NAME#&gt;
		&lt;#RETURN_NAME_PARAM_NAME#&gt;WTG3000_Pfd_Backlight_#ID#&lt;/#RETURN_NAME_PARAM_NAME#&gt;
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
			<li>
				<h4 id="g3000_mfd_backlight_var">G3000_MFD_Backlight_Var</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;ParametersFn Name=&quot;G3000_MFD_Backlight_Var&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;RETURN_TYPE_PARAM_NAME&gt;BACKLIGHT_VAR_TYPE&lt;/RETURN_TYPE_PARAM_NAME&gt;
		&lt;RETURN_NAME_PARAM_NAME&gt;BACKLIGHT_VAR_NAME&lt;/RETURN_NAME_PARAM_NAME&gt;
	&lt;/Parameters&gt;
	&lt;ReturnParameters&gt;
		&lt;#RETURN_TYPE_PARAM_NAME#&gt;L:1&lt;/#RETURN_TYPE_PARAM_NAME#&gt;
		&lt;#RETURN_NAME_PARAM_NAME#&gt;WTG3000_Mfd_Backlight_1&lt;/#RETURN_NAME_PARAM_NAME#&gt;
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
							<li>#RETURN_NAME_PARAM_NAME#</li>
						</ul>
					</div>
				</div>
			</li>
		</ul>
  <p> </p>

