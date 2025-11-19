"""
Dynamic Visualization Generator
Automatically creates charts based on available data columns
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import streamlit as st

def generate_dynamic_charts(tests_df):
    """
    Dynamically generate charts based on available columns in the dataframe
    FULLY DYNAMIC - Works with ANY parameters extracted from documents
    
    Args:
        tests_df: DataFrame with test results
        
    Returns:
        Dictionary of plotly figures organized by category
    """
    
    # Default color palette for unknown parameters
    DEFAULT_COLORS = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', 
                     '#1abc9c', '#e67e22', '#95a5a6', '#34495e', '#16a085']
    
    # Known parameter configurations (for better display names and normal ranges)
    # But we'll also handle unknown parameters dynamically
    PARAMETER_CONFIG = {
        # Blood Count Parameters
        'hemoglobin': {'name': 'Hemoglobin', 'unit': 'g/dL', 'normal': (12, 16), 'color': '#e74c3c', 'category': 'Blood Count'},
        'wbc_count': {'name': 'WBC Count', 'unit': 'K/μL', 'normal': (4, 11), 'color': '#f39c12', 'category': 'Blood Count'},
        'rbc_count': {'name': 'RBC Count', 'unit': 'M/μL', 'normal': (4.5, 5.5), 'color': '#c0392b', 'category': 'Blood Count'},
        'platelet_count': {'name': 'Platelet Count', 'unit': 'K/μL', 'normal': (150, 400), 'color': '#8e44ad', 'category': 'Blood Count'},
        
        # Metabolic Parameters
        'glucose': {'name': 'Glucose', 'unit': 'mg/dL', 'normal': (70, 100), 'color': '#9b59b6', 'category': 'Metabolic'},
        'hba1c': {'name': 'HbA1c', 'unit': '%', 'normal': (4, 5.7), 'color': '#3498db', 'category': 'Metabolic'},
        
        # Lipid Profile
        'cholesterol': {'name': 'Total Cholesterol', 'unit': 'mg/dL', 'normal': (0, 200), 'color': '#1abc9c', 'category': 'Lipid Profile'},
        'ldl': {'name': 'LDL Cholesterol', 'unit': 'mg/dL', 'normal': (0, 100), 'color': '#16a085', 'category': 'Lipid Profile'},
        'hdl': {'name': 'HDL Cholesterol', 'unit': 'mg/dL', 'normal': (40, 100), 'color': '#27ae60', 'category': 'Lipid Profile'},
        'triglycerides': {'name': 'Triglycerides', 'unit': 'mg/dL', 'normal': (0, 150), 'color': '#2ecc71', 'category': 'Lipid Profile'},
        
        # Liver Function
        'alt_sgpt': {'name': 'ALT (SGPT)', 'unit': 'U/L', 'normal': (7, 56), 'color': '#e67e22', 'category': 'Liver Function'},
        'ast_sgot': {'name': 'AST (SGOT)', 'unit': 'U/L', 'normal': (10, 40), 'color': '#d35400', 'category': 'Liver Function'},
        'bilirubin': {'name': 'Bilirubin', 'unit': 'mg/dL', 'normal': (0.1, 1.2), 'color': '#f39c12', 'category': 'Liver Function'},
        'alkaline_phosphatase': {'name': 'Alkaline Phosphatase', 'unit': 'U/L', 'normal': (44, 147), 'color': '#e74c3c', 'category': 'Liver Function'},
        
        # Kidney Function
        'creatinine': {'name': 'Creatinine', 'unit': 'mg/dL', 'normal': (0.7, 1.3), 'color': '#3498db', 'category': 'Kidney Function'},
        'bun': {'name': 'BUN (Blood Urea Nitrogen)', 'unit': 'mg/dL', 'normal': (7, 20), 'color': '#2980b9', 'category': 'Kidney Function'},
        'urea': {'name': 'Urea', 'unit': 'mg/dL', 'normal': (15, 40), 'color': '#1abc9c', 'category': 'Kidney Function'},
        'uric_acid': {'name': 'Uric Acid', 'unit': 'mg/dL', 'normal': (3.5, 7.2), 'color': '#16a085', 'category': 'Kidney Function'},
        
        # Thyroid Function
        'tsh': {'name': 'TSH', 'unit': 'μIU/mL', 'normal': (0.4, 4.0), 'color': '#9b59b6', 'category': 'Thyroid'},
        't3': {'name': 'T3', 'unit': 'ng/dL', 'normal': (80, 200), 'color': '#8e44ad', 'category': 'Thyroid'},
        't4': {'name': 'T4', 'unit': 'μg/dL', 'normal': (5, 12), 'color': '#6c3483', 'category': 'Thyroid'},
        
        # Electrolytes
        'sodium': {'name': 'Sodium', 'unit': 'mEq/L', 'normal': (136, 145), 'color': '#3498db', 'category': 'Electrolytes'},
        'potassium': {'name': 'Potassium', 'unit': 'mEq/L', 'normal': (3.5, 5.0), 'color': '#2980b9', 'category': 'Electrolytes'},
        'chloride': {'name': 'Chloride', 'unit': 'mEq/L', 'normal': (96, 106), 'color': '#1abc9c', 'category': 'Electrolytes'},
        'calcium': {'name': 'Calcium', 'unit': 'mg/dL', 'normal': (8.5, 10.5), 'color': '#16a085', 'category': 'Electrolytes'},
    }
    
    # Find available parameters in the dataframe (dynamic)
    reserved = {'test_id', 'patient_id', 'test_date'}
    available_params = []
    for col in tests_df.columns:
        col_lower = str(col).lower()
        if col_lower in reserved:
            continue
        # consider numeric series with at least one non-null
        try:
            series = pd.to_numeric(tests_df[col], errors='coerce')
        except Exception:
            continue
        if series.notna().any():
            available_params.append(col_lower)
    
    if not available_params:
        st.warning("No numeric parameters found in test data")
        return {}
    
    # Group parameters by category
    categories = {}
    for param in available_params:
        category = PARAMETER_CONFIG.get(param, {'category':'Other'}).get('category','Other')
        if category not in categories:
            categories[category] = []
        categories[category].append(param)
    
    # Generate charts for each category
    figures = {}
    
    for category, params in categories.items():
        # Determine grid size
        n_params = len(params)
        if n_params == 1:
            rows, cols = 1, 1
        elif n_params == 2:
            rows, cols = 1, 2
        elif n_params <= 4:
            rows, cols = 2, 2
        elif n_params <= 6:
            rows, cols = 2, 3
        else:
            rows, cols = 3, 3
        
        # Create subplots with dynamic titles
        subplot_titles = []
        for p in params[:rows*cols]:
            if p in PARAMETER_CONFIG:
                subplot_titles.append(PARAMETER_CONFIG[p]['name'])
            else:
                # Generate nice title from parameter name
                subplot_titles.append(p.replace('_', ' ').title())
        
        fig = make_subplots(
            rows=rows, cols=cols,
            subplot_titles=subplot_titles,
            vertical_spacing=0.15,
            horizontal_spacing=0.12
        )
        
        # Add traces for each parameter
        for idx, param in enumerate(params[:rows*cols]):
            row = (idx // cols) + 1
            col = (idx % cols) + 1
            
            # Get config or create default for unknown parameters
            default_cfg = {
                'name': param.replace('_',' ').title(), 
                'unit': '', 
                'normal': None, 
                'color': DEFAULT_COLORS[idx % len(DEFAULT_COLORS)], 
                'category': 'Other'
            }
            config = PARAMETER_CONFIG.get(param, default_cfg)
            param_data = tests_df[['test_date', param]].dropna()
            
            if not param_data.empty:
                # Add line trace
                fig.add_trace(
                    go.Scatter(
                        x=param_data['test_date'],
                        y=param_data[param],
                        mode='lines+markers',
                        name=config['name'],
                        line=dict(color=config['color'], width=3),
                        marker=dict(size=10, symbol='circle'),
                        hovertemplate=f"<b>Date</b>: %{{x}}<br><b>{config['name']}</b>: %{{y:.2f}} {config['unit']}<extra></extra>"
                    ),
                    row=row, col=col
                )
                
                # Add normal range lines
                if config['normal']:
                    min_val, max_val = config['normal']
                    # Lower bound
                    fig.add_hline(
                        y=min_val,
                        line_dash="dash",
                        line_color="green",
                        opacity=0.5,
                        row=row, col=col
                    )
                    # Upper bound
                    fig.add_hline(
                        y=max_val,
                        line_dash="dash",
                        line_color="red",
                        opacity=0.5,
                        row=row, col=col
                    )
                
                # Update axes
                fig.update_xaxes(title_text="Date", row=row, col=col)
                fig.update_yaxes(title_text=config['unit'], row=row, col=col)
        
        # Update layout
        fig.update_layout(
            title_text=f"{category} - Interactive Trends",
            height=300 * rows,
            showlegend=False,
            hovermode='closest'
        )
        
        figures[category] = fig
    
    return figures


def create_comparison_chart(tests_df, param1, param2):
    """Create a comparison chart between two parameters"""
    
    PARAMETER_CONFIG = {
        'urea': {'name': 'Urea', 'unit': 'mg/dL', 'color': '#1abc9c'},
        'bun': {'name': 'BUN', 'unit': 'mg/dL', 'color': '#2980b9'},
        'creatinine': {'name': 'Creatinine', 'unit': 'mg/dL', 'color': '#3498db'},
    }
    
    fig = go.Figure()
    
    # Add first parameter
    if param1 in tests_df.columns:
        data1 = tests_df[['test_date', param1]].dropna()
        if not data1.empty:
            config1 = PARAMETER_CONFIG.get(param1, {'name': param1.title(), 'unit': '', 'color': '#3498db'})
            fig.add_trace(go.Scatter(
                x=data1['test_date'],
                y=data1[param1],
                mode='lines+markers',
                name=config1['name'],
                line=dict(color=config1['color'], width=3),
                marker=dict(size=10),
                yaxis='y1'
            ))
    
    # Add second parameter
    if param2 in tests_df.columns:
        data2 = tests_df[['test_date', param2]].dropna()
        if not data2.empty:
            config2 = PARAMETER_CONFIG.get(param2, {'name': param2.title(), 'unit': '', 'color': '#e74c3c'})
            fig.add_trace(go.Scatter(
                x=data2['test_date'],
                y=data2[param2],
                mode='lines+markers',
                name=config2['name'],
                line=dict(color=config2['color'], width=3),
                marker=dict(size=10),
                yaxis='y2'
            ))
    
    # Update layout with dual y-axes
    fig.update_layout(
        title=f"{param1.upper()} vs {param2.upper()} Comparison",
        xaxis=dict(title="Date"),
        yaxis=dict(title=f"{param1.upper()}", side="left"),
        yaxis2=dict(title=f"{param2.upper()}", side="right", overlaying="y"),
        height=400,
        hovermode='x unified',
        legend=dict(x=0.5, y=1.1, orientation='h')
    )
    
    return fig


def get_available_parameters(tests_df):
    """Get list of available numeric parameters in the dataframe"""
    if tests_df is None or tests_df.empty:
        return []
    numeric_cols = tests_df.select_dtypes(include=['float64', 'int64', 'float32', 'int32', 'float', 'int']).columns
    reserved = {'test_id', 'patient_id', 'test_date'}
    return [col for col in numeric_cols if col not in reserved and not tests_df[col].isna().all()]
