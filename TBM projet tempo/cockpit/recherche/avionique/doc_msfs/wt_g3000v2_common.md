# Common<no value>
<a href="..\..\..\..\..\template-explorer\" class="link_back_header">[Go back to index]</a>
		<h2 id="top">WorkingTitle\GlassCockpit\G3000v2\BehaviorsV1\Common.xml</h2>
		<div class="collapsible">Source XML</div>
		<div class="xmlSource collapsibleContent">&lt;ModelBehaviors&gt;
  &lt;ParametersFn Name=&quot;G3000_Emissive_Power_Curve&quot;&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;PREFIX&gt;&lt;/PREFIX&gt;
		&lt;/Parameters&gt;
		&lt;Parameters Type=&quot;Default&quot;&gt;
			&lt;Condition NotEmpty=&quot;PREFIX&quot;&gt;
				&lt;True&gt;
					&lt;#PREFIX#_EMISSIVE_MIN&gt;0&lt;/#PREFIX#_EMISSIVE_MIN&gt;
					&lt;#PREFIX#_EMISSIVE_MAX&gt;1&lt;/#PREFIX#_EMISSIVE_MAX&gt;
					&lt;#PREFIX#_EMISSIVE_GAMMA&gt;2.2&lt;/#PREFIX#_EMISSIVE_GAMMA&gt;
					&lt;#PREFIX#_EMISSIVE_INPUT&gt;0&lt;/#PREFIX#_EMISSIVE_INPUT&gt;
					&lt;RETURN_PARAM_NAME&gt;#PREFIX#_EMISSIVE_CODE&lt;/RETURN_PARAM_NAME&gt;
				&lt;/True&gt;
				&lt;False&gt;
					&lt;EMISSIVE_MIN&gt;0&lt;/EMISSIVE_MIN&gt;
					&lt;EMISSIVE_MAX&gt;1&lt;/EMISSIVE_MAX&gt;
					&lt;EMISSIVE_GAMMA&gt;2.2&lt;/EMISSIVE_GAMMA&gt;
					&lt;EMISSIVE_INPUT&gt;0&lt;/EMISSIVE_INPUT&gt;
					&lt;RETURN_PARAM_NAME&gt;EMISSIVE_CODE&lt;/RETURN_PARAM_NAME&gt;
				&lt;/False&gt;
			&lt;/Condition&gt;
		&lt;/Parameters&gt;
		&lt;Parameters Type=&quot;Override&quot;&gt;
			&lt;Condition NotEmpty=&quot;PREFIX&quot;&gt;
				&lt;EMISSIVE_MIN Process=&quot;Param&quot;&gt;#PREFIX#_EMISSIVE_MIN&lt;/EMISSIVE_MIN&gt;
				&lt;EMISSIVE_MAX Process=&quot;Param&quot;&gt;#PREFIX#_EMISSIVE_MAX&lt;/EMISSIVE_MAX&gt;
				&lt;EMISSIVE_GAMMA Process=&quot;Param&quot;&gt;#PREFIX#_EMISSIVE_GAMMA&lt;/EMISSIVE_GAMMA&gt;
				&lt;EMISSIVE_INPUT Process=&quot;Param&quot;&gt;#PREFIX#_EMISSIVE_INPUT&lt;/EMISSIVE_INPUT&gt;
			&lt;/Condition&gt;
		&lt;/Parameters&gt;
		&lt;ReturnParameters&gt;
			&lt;#RETURN_PARAM_NAME#&gt;#EMISSIVE_MIN# #EMISSIVE_INPUT# #EMISSIVE_GAMMA# pow #EMISSIVE_MAX# #EMISSIVE_MIN# - * +&lt;/#RETURN_PARAM_NAME#&gt;
		&lt;/ReturnParameters&gt;
	&lt;/ParametersFn&gt;
&lt;/ModelBehaviors&gt;</div>
  <p> </p>

  <p> </p>

		<h3>ParametersFn</h3>
		<ul>
			<li>
				<h4 id="g3000_emissive_power_curve">G3000_Emissive_Power_Curve</h4>
				<div class="collapsible">Definition from XML</div>
				<div class="xmlSource collapsibleContent">&lt;ParametersFn Name=&quot;G3000_Emissive_Power_Curve&quot;&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;PREFIX/&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Default&quot;&gt;
		&lt;Condition NotEmpty=&quot;PREFIX&quot;&gt;
			&lt;True&gt;
				&lt;#PREFIX#_EMISSIVE_MIN&gt;0&lt;/#PREFIX#_EMISSIVE_MIN&gt;
				&lt;#PREFIX#_EMISSIVE_MAX&gt;1&lt;/#PREFIX#_EMISSIVE_MAX&gt;
				&lt;#PREFIX#_EMISSIVE_GAMMA&gt;2.2&lt;/#PREFIX#_EMISSIVE_GAMMA&gt;
				&lt;#PREFIX#_EMISSIVE_INPUT&gt;0&lt;/#PREFIX#_EMISSIVE_INPUT&gt;
				&lt;RETURN_PARAM_NAME&gt;#PREFIX#_EMISSIVE_CODE&lt;/RETURN_PARAM_NAME&gt;
			&lt;/True&gt;
			&lt;False&gt;
				&lt;EMISSIVE_MIN&gt;0&lt;/EMISSIVE_MIN&gt;
				&lt;EMISSIVE_MAX&gt;1&lt;/EMISSIVE_MAX&gt;
				&lt;EMISSIVE_GAMMA&gt;2.2&lt;/EMISSIVE_GAMMA&gt;
				&lt;EMISSIVE_INPUT&gt;0&lt;/EMISSIVE_INPUT&gt;
				&lt;RETURN_PARAM_NAME&gt;EMISSIVE_CODE&lt;/RETURN_PARAM_NAME&gt;
			&lt;/False&gt;
		&lt;/Condition&gt;
	&lt;/Parameters&gt;
	&lt;Parameters Type=&quot;Override&quot;&gt;
		&lt;Condition NotEmpty=&quot;PREFIX&quot;&gt;
			&lt;EMISSIVE_MIN Process=&quot;Param&quot;&gt;#PREFIX#_EMISSIVE_MIN&lt;/EMISSIVE_MIN&gt;
			&lt;EMISSIVE_MAX Process=&quot;Param&quot;&gt;#PREFIX#_EMISSIVE_MAX&lt;/EMISSIVE_MAX&gt;
			&lt;EMISSIVE_GAMMA Process=&quot;Param&quot;&gt;#PREFIX#_EMISSIVE_GAMMA&lt;/EMISSIVE_GAMMA&gt;
			&lt;EMISSIVE_INPUT Process=&quot;Param&quot;&gt;#PREFIX#_EMISSIVE_INPUT&lt;/EMISSIVE_INPUT&gt;
		&lt;/Condition&gt;
	&lt;/Parameters&gt;
	&lt;ReturnParameters&gt;
		&lt;#RETURN_PARAM_NAME#&gt;#EMISSIVE_MIN# #EMISSIVE_INPUT# #EMISSIVE_GAMMA# pow #EMISSIVE_MAX# #EMISSIVE_MIN# - * +&lt;/#RETURN_PARAM_NAME#&gt;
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
								<li>PREFIX</li>
							</ul>
						</div>
					</li>
					<li>
						<span class="templateParametersDefault">Default</span>
						<div>
							<p class="mb_params">Condition: NotEmpty(PREFIX)</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: True</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>#PREFIX#_EMISSIVE_MIN</li>
												<li>#PREFIX#_EMISSIVE_MAX</li>
												<li>#PREFIX#_EMISSIVE_GAMMA</li>
												<li>#PREFIX#_EMISSIVE_INPUT</li>
												<li>RETURN_PARAM_NAME (using PREFIX)</li>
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
												<li>EMISSIVE_MIN</li>
												<li>EMISSIVE_MAX</li>
												<li>EMISSIVE_GAMMA</li>
												<li>EMISSIVE_INPUT</li>
												<li>RETURN_PARAM_NAME</li>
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
							<p class="mb_params">Condition: NotEmpty(PREFIX)</p>
							<ul>
								
								<li>
									<div>
										<div class="collapsible">Case: True</div>
										<div class="collapsibleContent">
											<p class="mb_params">Parameters set:</p>
											<ul>
												<li>EMISSIVE_MIN (using PREFIX)</li>
												<li>EMISSIVE_MAX (using PREFIX)</li>
												<li>EMISSIVE_GAMMA (using PREFIX)</li>
												<li>EMISSIVE_INPUT (using PREFIX)</li>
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
							<li>#RETURN_PARAM_NAME# (using EMISSIVE_MIN, EMISSIVE_INPUT, EMISSIVE_GAMMA, EMISSIVE_MAX)</li>
						</ul>
					</div>
				</div>
			</li>
		</ul>
  <p> </p>

