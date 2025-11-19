"""
AI-Powered Dynamic Graph Generator
Uses Gemini to generate custom visualization code based on extracted parameters
"""

import json
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import google.generativeai as genai
from typing import Dict, List, Any, Optional
import traceback

class AIGraphGenerator:
    """Generate custom graphs using AI based on extracted medical data"""
    
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        print("✅ AI Graph Generator initialized!")
    
    def generate_visualization_code(self, parameters: List[Dict], patient_info: Dict) -> str:
        """
        Ask AI to generate Python code for visualizing the medical parameters
        """
        # Prepare parameter summary for AI
        categories = {}
        
        for param in parameters:
            cat = param.get('category', 'General')
            if cat not in categories:
                categories[cat] = []
            categories[cat].append({
                'name': param.get('parameter_name'),
                'value': param.get('value'),
                'unit': param.get('unit'),
                'ref_min': param.get('ref_min'),
                'ref_max': param.get('ref_max')
            })
        
        prompt = f"""Generate Python code to create beautiful medical data visualizations using Plotly.

PATIENT INFO:
{json.dumps(patient_info, indent=2)}

PARAMETERS BY CATEGORY:
{json.dumps(categories, indent=2)}

Generate a complete Python function called 'create_medical_dashboard' that:
1. Creates a comprehensive dashboard with multiple subplots
2. Groups parameters by their medical categories
3. Uses appropriate chart types (bar charts for single values, line charts for trends)
4. Color-codes based on reference ranges (green=normal, yellow=borderline, red=abnormal)
5. Adds reference lines where applicable
6. Creates a summary statistics section

The function should:
- Take parameters_data (list of dicts) as input
- Return a plotly figure object
- Handle any number of parameters dynamically
- Be production-ready with proper error handling

IMPORTANT:
- Use plotly.graph_objects and plotly.subplots
- Make the layout responsive and beautiful
- Add hover information for all data points
- Use medical color schemes (greens for normal, reds for abnormal)
- Include annotations for critical values

Return ONLY the Python code, no explanations. The code should be immediately executable.

Start with:
```python
def create_medical_dashboard(parameters_data, patient_info=None):
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    import pandas as pd
    
    # Your code here
```
"""
        
        try:
            response = self.model.generate_content(prompt)
            code = response.text.strip()
            
            # Clean the code
            if '```python' in code:
                code = code.split('```python')[1].split('```')[0]
            elif '```' in code:
                code = code.split('```')[1].split('```')[0]
            
            return code
            
        except Exception as e:
            print(f"⚠️ Error generating visualization code: {e}")
            return None
    
    def execute_generated_code(self, code: str, parameters_data: List[Dict], patient_info: Dict = None):
        """
        Safely execute the generated visualization code
        """
        try:
            # Create a safe namespace for execution
            namespace = {
                'parameters_data': parameters_data,
                'patient_info': patient_info,
                '__builtins__': __builtins__,
                'go': go,
                'make_subplots': make_subplots,
                'pd': pd
            }
            
            # Execute the generated code
            exec(code, namespace)
            
            # Call the generated function
            if 'create_medical_dashboard' in namespace:
                fig = namespace['create_medical_dashboard'](parameters_data, patient_info)
                return fig
            else:
                print("⚠️ Generated code doesn't contain create_medical_dashboard function")
                return None
                
        except Exception as e:
            print(f"⚠️ Error executing generated code: {e}")
            print(f"Traceback: {traceback.format_exc()}")
            return None
    
    def generate_category_specific_charts(self, category: str, params: List[Dict]) -> str:
        """
        Generate category-specific visualization code
        """
        prompt = f"""Generate Python code for a medical visualization focusing on {category} parameters.

PARAMETERS:
{json.dumps(params, indent=2)}

Create a function 'create_{category.lower().replace(' ', '_')}_chart' that:
1. Creates an appropriate visualization for these {category} parameters
2. Shows values with their reference ranges
3. Highlights abnormal values
4. Uses medical best practices for this type of data

Consider the medical context:
- If it's kidney function: show filtration rates, creatinine trends
- If it's liver function: show enzyme levels with upper limits
- If it's lipid profile: show cardiovascular risk indicators
- If it's blood counts: show cell distributions
- If it's vitamins: show deficiency/sufficiency levels
- If it's thyroid: show hormone cascade

Return ONLY executable Python code using plotly.
"""
        
        try:
            response = self.model.generate_content(prompt)
            code = response.text.strip()
            
            if '```python' in code:
                code = code.split('```python')[1].split('```')[0]
            elif '```' in code:
                code = code.split('```')[1].split('```')[0]
            
            return code
            
        except Exception as e:
            print(f"⚠️ Error generating {category} chart code: {e}")
            return None
    
    def generate_comparison_analysis(self, parameters: List[Dict]) -> Dict[str, Any]:
        """
        Use AI to analyze parameters and suggest comparisons
        """
        prompt = f"""Analyze these medical parameters and suggest meaningful comparisons and insights.

PARAMETERS:
{json.dumps(parameters[:50], indent=2)}

Provide a JSON response with:
{{
    "correlations": [
        {{
            "param1": "parameter name",
            "param2": "parameter name",
            "relationship": "description of medical relationship",
            "visualization": "suggested chart type"
        }}
    ],
    "risk_indicators": [
        {{
            "parameter": "name",
            "risk_level": "low/medium/high",
            "reason": "medical explanation"
        }}
    ],
    "recommended_charts": [
        {{
            "title": "chart title",
            "type": "bar/line/scatter/heatmap",
            "parameters": ["list", "of", "parameters"],
            "purpose": "what this chart shows"
        }}
    ]
}}

Focus on medically meaningful relationships only.
"""
        
        try:
            response = self.model.generate_content(prompt)
            text = response.text.strip()
            
            # Clean JSON
            if '```json' in text:
                text = text.split('```json')[1].split('```')[0]
            elif '```' in text:
                text = text.split('```')[1].split('```')[0]
            
            analysis = json.loads(text)
            return analysis
            
        except Exception as e:
            print(f"⚠️ Error generating analysis: {e}")
            return {"correlations": [], "risk_indicators": [], "recommended_charts": []}


class DynamicMedicalVisualizer:
    """Create visualizations dynamically based on any medical parameters"""
    
    def __init__(self, ai_generator: AIGraphGenerator):
        self.ai_generator = ai_generator
    
    def create_adaptive_dashboard(self, parameters: List[Dict], patient_info: Dict = None) -> go.Figure:
        """
        Create a fully adaptive dashboard based on extracted parameters
        """
        print("🎨 Generating adaptive dashboard with AI...")
        
        # Group parameters by category
        categories = {}
        for param in parameters:
            cat = param.get('category', 'General')
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(param)
        
        # Get AI analysis
        analysis = self.ai_generator.generate_comparison_analysis(parameters)
        
        # Generate main dashboard code
        dashboard_code = self.ai_generator.generate_visualization_code(parameters, patient_info)
        
        if dashboard_code:
            # Execute the generated code
            fig = self.ai_generator.execute_generated_code(dashboard_code, parameters, patient_info)
            
            if fig:
                return fig
        
        # Fallback to template-based visualization
        return self.create_fallback_dashboard(categories, analysis)
    
    def create_fallback_dashboard(self, categories: Dict, analysis: Dict) -> go.Figure:
        """
        Fallback dashboard if AI generation fails
        """
        n_categories = len(categories)
        n_cols = min(3, n_categories)
        n_rows = (n_categories + n_cols - 1) // n_cols
        
        fig = make_subplots(
            rows=n_rows, cols=n_cols,
            subplot_titles=list(categories.keys()),
            specs=[[{'type': 'bar'} for _ in range(n_cols)] for _ in range(n_rows)]
        )
        
        row = 1
        col = 1
        
        for category, params in categories.items():
            # Prepare data
            names = []
            values = []
            colors = []
            
            for param in params[:15]:  # Limit for visibility
                names.append(param.get('parameter_name', 'Unknown')[:20])
                val = param.get('value', 0)
                values.append(float(val) if val else 0)
                
                # Determine color based on reference range
                if param.get('ref_min') and param.get('ref_max') and val:
                    val = float(val)
                    ref_min = float(param['ref_min'])
                    ref_max = float(param['ref_max'])
                    
                    if val < ref_min:
                        colors.append('#3498db')  # Blue for low
                    elif val > ref_max:
                        colors.append('#e74c3c')  # Red for high
                    else:
                        colors.append('#2ecc71')  # Green for normal
                else:
                    colors.append('#95a5a6')  # Gray for unknown
            
            # Add trace
            fig.add_trace(
                go.Bar(
                    x=names,
                    y=values,
                    marker_color=colors,
                    showlegend=False,
                    hovertemplate='<b>%{x}</b><br>Value: %{y}<extra></extra>'
                ),
                row=row, col=col
            )
            
            # Update position
            col += 1
            if col > n_cols:
                col = 1
                row += 1
        
        # Update layout
        fig.update_layout(
            title=f"Medical Test Results Dashboard",
            height=400 * n_rows,
            showlegend=False,
            hovermode='closest'
        )
        
        return fig
    
    def create_ai_powered_report(self, parameters: List[Dict], patient_info: Dict) -> Dict[str, Any]:
        """
        Generate a complete AI-powered medical report with visualizations
        """
        report = {
            'patient_info': patient_info,
            'visualizations': [],
            'analysis': {},
            'recommendations': []
        }
        
        # Get AI analysis
        print("🤖 Analyzing medical data with AI...")
        analysis = self.ai_generator.generate_comparison_analysis(parameters)
        report['analysis'] = analysis
        
        # Group parameters by category
        categories = {}
        for param in parameters:
            cat = param.get('category', 'General')
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(param)
        
        # Generate category-specific charts
        print("📊 Generating category-specific visualizations...")
        for category, params in categories.items():
            print(f"   • Creating {category} chart...")
            
            # Use fallback chart for now (AI generation can be slow)
            fig = self.create_category_chart(category, params)
            if fig:
                report['visualizations'].append({
                    'category': category,
                    'figure': fig,
                    'param_count': len(params)
                })
        
        # Generate recommendations based on analysis
        if analysis.get('risk_indicators'):
            for risk in analysis['risk_indicators']:
                if risk.get('risk_level') in ['medium', 'high']:
                    report['recommendations'].append({
                        'parameter': risk['parameter'],
                        'level': risk['risk_level'],
                        'action': f"Monitor {risk['parameter']} - {risk.get('reason', 'Abnormal value detected')}"
                    })
        
        return report
    
    def create_category_chart(self, category: str, params: List[Dict]) -> go.Figure:
        """Create a simple chart for a category"""
        names = [p.get('parameter_name', 'Unknown')[:30] for p in params[:15]]
        values = [float(p.get('value', 0)) if p.get('value') else 0 for p in params[:15]]
        
        colors = []
        for p in params[:15]:
            val = p.get('value')
            ref_min = p.get('ref_min')
            ref_max = p.get('ref_max')
            
            if val and ref_min and ref_max:
                val = float(val)
                ref_min = float(ref_min)
                ref_max = float(ref_max)
                
                if val < ref_min:
                    colors.append('#3498db')
                elif val > ref_max:
                    colors.append('#e74c3c')
                else:
                    colors.append('#2ecc71')
            else:
                colors.append('#95a5a6')
        
        fig = go.Figure(data=[
            go.Bar(
                x=names,
                y=values,
                marker_color=colors,
                text=values,
                textposition='auto',
            )
        ])
        
        fig.update_layout(
            title=f"{category} - Test Results",
            xaxis_title="Parameter",
            yaxis_title="Value",
            height=400,
            showlegend=False
        )
        
        return fig


def integrate_ai_visualizations(pipeline, patient_id: int, extracted_data: Dict):
    """
    Integration function to add AI-powered visualizations to your pipeline
    """
    # Initialize AI graph generator
    ai_gen = AIGraphGenerator(pipeline.ai_extractor.model._api_key if hasattr(pipeline.ai_extractor.model, '_api_key') else "")
    visualizer = DynamicMedicalVisualizer(ai_gen)
    
    # Get parameters
    all_params = extracted_data.get('all_parameters', [])
    patient_info = extracted_data.get('patient_info', {})
    
    if all_params:
        print("\n🎨 Creating AI-powered visualizations...")
        
        # Create adaptive dashboard
        dashboard_fig = visualizer.create_adaptive_dashboard(all_params, patient_info)
        if dashboard_fig:
            dashboard_fig.show()
        
        # Generate complete report
        report = visualizer.create_ai_powered_report(all_params, patient_info)
        
        # Display all generated visualizations
        for viz in report['visualizations']:
            if viz.get('figure'):
                viz['figure'].show()
        
        # Show analysis insights
        if report['analysis'].get('correlations'):
            print("\n🔬 AI-Discovered Correlations:")
            for corr in report['analysis']['correlations']:
                print(f"   • {corr['param1']} ↔ {corr['param2']}: {corr['relationship']}")
        
        if report['recommendations']:
            print("\n💊 AI Recommendations:")
            for rec in report['recommendations']:
                print(f"   • {rec['action']}")
        
        return report
    
    return None
