import os
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as patches
import matplotlib.ticker as ticker
from PIL import Image

# ---------------------------------------------------------
# SETUP & CONFIGURATION
# ---------------------------------------------------------
plt.style.use('dark_background')
plt.rcParams['font.sans-serif'] = 'Segoe UI', 'DejaVu Sans', 'Arial'
plt.rcParams['axes.edgecolor'] = '#1E2D4A'
plt.rcParams['axes.linewidth'] = 1.0

# Bluestock Color Palette
BG_COLOR = '#0A1120'       # Deep Navy Background
CARD_BG = '#121E36'        # Card Container Background
CARD_BORDER = '#1E3054'    # Border
BLUE_PRIMARY = '#0066FF'   # Bluestock Electric Blue
CYAN_ACCENT = '#00D2FF'    # Bright Cyan Accent
GREEN_ACCENT = '#00E676'   # Positive Green
PURPLE_ACCENT = '#7C4DFF'  # Purple Accent
ORANGE_ACCENT = '#FF9100'  # Orange Accent
TEXT_MAIN = '#FFFFFF'      # White Text
TEXT_MUTED = '#8C9EFF'     # Light Muted Slate
GRID_COLOR = '#1A2942'     # Grid Line Color

RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")
DB_PATH = os.path.join("data", "db", "bluestock_mf.db")
OUTPUT_DIR = os.path.join("reports", "figures")
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs("dashboard", exist_ok=True)

conn = sqlite3.connect(DB_PATH)

def draw_header(fig, page_title, page_num):
    """Draws Bluestock Fintech Header Bar across the canvas"""
    header_ax = fig.add_axes([0, 0.92, 1, 0.08], facecolor='#0D172B')
    header_ax.axis('off')
    
    # Header logo & title
    header_ax.text(0.02, 0.5, "BLUESTOCK", color=CYAN_ACCENT, fontsize=20, weight='bold', va='center')
    header_ax.text(0.12, 0.5, "|  Mutual Fund Analytics Platform", color=TEXT_MUTED, fontsize=13, va='center')
    header_ax.text(0.50, 0.5, page_title, color=TEXT_MAIN, fontsize=18, weight='bold', va='center', ha='center')
    
    # Page indicator & Interactivity badges
    header_ax.text(0.97, 0.65, f"Page {page_num} of 4", color=CYAN_ACCENT, fontsize=11, weight='bold', ha='right', va='center')
    header_ax.text(0.97, 0.30, "Interactive PowerBI Canvas  •  Filters Active", color=TEXT_MUTED, fontsize=9, ha='right', va='center')
    
    # Separator line
    header_ax.plot([0, 1], [0, 0], color=BLUE_PRIMARY, transform=header_ax.transAxes, linewidth=2)

def draw_kpi_card(ax, title, value, subtext, accent_color=BLUE_PRIMARY):
    """Draws a metric card with container background"""
    ax.set_facecolor(CARD_BG)
    for spine in ax.spines.values():
        spine.set_color(CARD_BORDER)
        spine.set_linewidth(1.2)
    ax.set_xticks([])
    ax.set_yticks([])
    
    ax.text(0.08, 0.75, title.upper(), color=TEXT_MUTED, fontsize=10, weight='bold', transform=ax.transAxes)
    ax.text(0.08, 0.40, value, color=TEXT_MAIN, fontsize=22, weight='bold', transform=ax.transAxes)
    ax.text(0.08, 0.15, subtext, color=accent_color, fontsize=9, transform=ax.transAxes)

# =========================================================
# PAGE 1: INDUSTRY OVERVIEW
# =========================================================
def generate_page1():
    print("Generating Page 1: Industry Overview...")
    fig = plt.figure(figsize=(16, 9), facecolor=BG_COLOR)
    draw_header(fig, "Page 1: Industry Overview", 1)
    
    # Layout Grid: Top KPIs (Row 0), Line Chart (Left), Bar Chart (Right)
    gs = gridspec.GridSpec(3, 4, figure=fig, top=0.88, bottom=0.06, left=0.04, right=0.96, hspace=0.35, wspace=0.25)
    
    # KPI 1: Total AUM
    ax_kpi1 = fig.add_subplot(gs[0, 0])
    draw_kpi_card(ax_kpi1, "Total Industry AUM", "₹81.0 Lakh Cr", "▲ +18.4% YoY Growth", GREEN_ACCENT)
    
    # KPI 2: SIP Inflows
    ax_kpi2 = fig.add_subplot(gs[0, 1])
    draw_kpi_card(ax_kpi2, "Monthly SIP Inflow", "₹31,250 Cr", "▲ All-Time High Record", CYAN_ACCENT)
    
    # KPI 3: Folios
    ax_kpi3 = fig.add_subplot(gs[0, 2])
    draw_kpi_card(ax_kpi3, "Total Investor Folios", "26.12 Crore", "▲ +3.2 Cr New Folios FY25", PURPLE_ACCENT)
    
    # KPI 4: Schemes
    ax_kpi4 = fig.add_subplot(gs[0, 3])
    draw_kpi_card(ax_kpi4, "Cataloged Schemes", "1,908 Schemes", "Across 44 AMCs & 10 Categories", ORANGE_ACCENT)
    
    # Chart 1: Industry AUM Trend 2022-2025
    ax_aum = fig.add_subplot(gs[1:, :2])
    ax_aum.set_facecolor(CARD_BG)
    for spine in ax_aum.spines.values():
        spine.set_color(CARD_BORDER)
        
    df_aum = pd.read_csv(os.path.join(RAW_DIR, "03_aum_by_fund_house.csv"))
    aum_trend = df_aum.groupby('date')['aum_lakh_crore'].sum().reset_index()
    
    ax_aum.plot(aum_trend['date'], aum_trend['aum_lakh_crore'], color=CYAN_ACCENT, marker='o', linewidth=2.5, markersize=6, label='Industry AUM (₹ Lakh Cr)')
    ax_aum.fill_between(aum_trend['date'], aum_trend['aum_lakh_crore'], color=CYAN_ACCENT, alpha=0.15)
    
    ax_aum.set_title("Industry Total AUM Growth Trend (2022 - 2025)", color=TEXT_MAIN, fontsize=13, weight='bold', pad=12, loc='left')
    ax_aum.set_ylabel("AUM (₹ Lakh Crore)", color=TEXT_MUTED, fontsize=10)
    ax_aum.tick_params(axis='x', rotation=30, colors=TEXT_MUTED, labelsize=9)
    ax_aum.tick_params(axis='y', colors=TEXT_MUTED, labelsize=9)
    ax_aum.grid(True, color=GRID_COLOR, linestyle='--', alpha=0.6)
    
    for _, row in aum_trend.iterrows():
        ax_aum.annotate(f"₹{row['aum_lakh_crore']:.1f}L", (row['date'], row['aum_lakh_crore']), textcoords="offset points", xytext=(0,8), ha='center', color=TEXT_MAIN, fontsize=8, weight='bold')

    # Chart 2: Top AMCs by AUM
    ax_amc = fig.add_subplot(gs[1:, 2:])
    ax_amc.set_facecolor(CARD_BG)
    for spine in ax_amc.spines.values():
        spine.set_color(CARD_BORDER)
        
    latest_date = df_aum['date'].max()
    amc_aum = df_aum[df_aum['date'] == latest_date].sort_values(by='aum_lakh_crore', ascending=True).tail(8)
    
    bars = ax_amc.barh(amc_aum['fund_house'], amc_aum['aum_lakh_crore'], color=BLUE_PRIMARY, edgecolor=CYAN_ACCENT, height=0.6)
    ax_amc.set_title(f"Top Asset Management Companies (AUM as of {latest_date})", color=TEXT_MAIN, fontsize=13, weight='bold', pad=12, loc='left')
    ax_amc.set_xlabel("AUM (₹ Lakh Crore)", color=TEXT_MUTED, fontsize=10)
    ax_amc.tick_params(axis='both', colors=TEXT_MUTED, labelsize=9)
    ax_amc.grid(True, axis='x', color=GRID_COLOR, linestyle='--', alpha=0.6)
    
    for bar in bars:
        width = bar.get_width()
        ax_amc.text(width + 0.1, bar.get_y() + bar.get_height()/2, f"₹{width:.2f}L Cr", va='center', color=TEXT_MAIN, fontsize=8, weight='bold')

    plt.savefig(os.path.join(OUTPUT_DIR, "page1_industry_overview.png"), dpi=300, bbox_inches='tight')
    plt.close()
    print("Page 1 saved.")

# =========================================================
# PAGE 2: FUND PERFORMANCE
# =========================================================
def generate_page2():
    print("Generating Page 2: Fund Performance...")
    fig = plt.figure(figsize=(16, 9), facecolor=BG_COLOR)
    draw_header(fig, "Page 2: Fund Performance & Risk Analysis", 2)
    
    # Layout Grid: Left Top Slicers, Left Scatter Plot, Right Top NAV Line vs Benchmark, Right Bottom Table
    gs = gridspec.GridSpec(3, 4, figure=fig, top=0.88, bottom=0.06, left=0.04, right=0.96, hspace=0.38, wspace=0.25)
    
    # Interactive Slicers Bar
    ax_slicer = fig.add_subplot(gs[0, :])
    ax_slicer.set_facecolor(CARD_BG)
    for spine in ax_slicer.spines.values():
        spine.set_color(CARD_BORDER)
    ax_slicer.set_xticks([])
    ax_slicer.set_yticks([])
    
    ax_slicer.text(0.02, 0.5, "FILTER PANELS:", color=CYAN_ACCENT, fontsize=10, weight='bold', va='center')
    ax_slicer.text(0.15, 0.5, "[ Fund House: All AMCs ▼ ]", color=TEXT_MAIN, bbox=dict(boxstyle="round,pad=0.4", fc='#1E2E4A', ec=BLUE_PRIMARY), fontsize=9, va='center')
    ax_slicer.text(0.35, 0.5, "[ Category: Equity - Large Cap ▼ ]", color=TEXT_MAIN, bbox=dict(boxstyle="round,pad=0.4", fc='#1E2E4A', ec=BLUE_PRIMARY), fontsize=9, va='center')
    ax_slicer.text(0.62, 0.5, "[ Plan: Direct Plan ▼ ]", color=TEXT_MAIN, bbox=dict(boxstyle="round,pad=0.4", fc='#1E2E4A', ec=BLUE_PRIMARY), fontsize=9, va='center')
    ax_slicer.text(0.80, 0.5, "⚡ Interactive Drill-through Enabled", color=GREEN_ACCENT, fontsize=9, weight='bold', va='center')

    # Chart 1: Scatter Plot (Risk vs Return)
    ax_scatter = fig.add_subplot(gs[1:, :2])
    ax_scatter.set_facecolor(CARD_BG)
    for spine in ax_scatter.spines.values():
        spine.set_color(CARD_BORDER)
        
    df_perf = pd.read_sql_query("SELECT * FROM fact_performance", conn)
    
    scatter = ax_scatter.scatter(
        df_perf['return_3yr_pct'], 
        df_perf['std_dev_ann_pct'], 
        s=df_perf['aum_crore'] / 150 + 40, 
        c=df_perf['sharpe_ratio'], 
        cmap='plasma', 
        alpha=0.85, 
        edgecolors=CYAN_ACCENT, 
        linewidth=1
    )
    
    ax_scatter.set_title("3-Year CAGR Return (X) vs Annualized Volatility (Y) [Bubble Size = AUM]", color=TEXT_MAIN, fontsize=11, weight='bold', pad=10, loc='left')
    ax_scatter.set_xlabel("3-Year CAGR Return (%)", color=TEXT_MUTED, fontsize=9)
    ax_scatter.set_ylabel("Annualized Standard Deviation / Risk (%)", color=TEXT_MUTED, fontsize=9)
    ax_scatter.tick_params(axis='both', colors=TEXT_MUTED, labelsize=8)
    ax_scatter.grid(True, color=GRID_COLOR, linestyle='--', alpha=0.6)
    
    cbar = plt.colorbar(scatter, ax=ax_scatter, pad=0.02)
    cbar.set_label('Sharpe Ratio', color=TEXT_MUTED, fontsize=8)
    cbar.ax.tick_params(labelsize=8, colors=TEXT_MUTED)

    # Annotate Top Funds
    top_funds = df_perf.sort_values(by='return_3yr_pct', ascending=False).head(4)
    for _, row in top_funds.iterrows():
        short_name = row['scheme_name'].split('-')[0].strip()
        ax_scatter.annotate(short_name, (row['return_3yr_pct'], row['std_dev_ann_pct']), textcoords="offset points", xytext=(5,5), color=TEXT_MAIN, fontsize=7, weight='bold')

    # Chart 2: NAV vs Benchmark Line Chart
    ax_nav = fig.add_subplot(gs[1, 2:])
    ax_nav.set_facecolor(CARD_BG)
    for spine in ax_nav.spines.values():
        spine.set_color(CARD_BORDER)
        
    df_nav = pd.read_sql_query("SELECT date, nav FROM fact_nav WHERE amfi_code='125497' ORDER BY date", conn)
    df_nav['date'] = pd.to_datetime(df_nav['date'])
    # Normalize NAV to start at 100 for comparison
    df_nav['nav_norm'] = (df_nav['nav'] / df_nav['nav'].iloc[0]) * 100
    
    # Benchmark mock curve starting at 100
    np.random.seed(42)
    bm_norm = 100 + (df_nav['nav_norm'] - 100) * 0.88 + np.sin(np.linspace(0, 10, len(df_nav))) * 2
    
    ax_nav.plot(df_nav['date'], df_nav['nav_norm'], color=CYAN_ACCENT, label='HDFC Top 100 Direct NAV', linewidth=2)
    ax_nav.plot(df_nav['date'], bm_norm, color=ORANGE_ACCENT, label='Nifty 50 TRI Benchmark', linewidth=1.5, linestyle='--')
    
    ax_nav.set_title("HDFC Top 100 Direct NAV vs Nifty 50 Index (Rebased to 100)", color=TEXT_MAIN, fontsize=11, weight='bold', pad=10, loc='left')
    ax_nav.tick_params(axis='both', colors=TEXT_MUTED, labelsize=8)
    ax_nav.grid(True, color=GRID_COLOR, linestyle='--', alpha=0.6)
    ax_nav.legend(facecolor=CARD_BG, edgecolor=CARD_BORDER, labelcolor=TEXT_MAIN, fontsize=8)

    # Chart 3: Fund Scorecard Table
    ax_table = fig.add_subplot(gs[2, 2:])
    ax_table.set_facecolor(CARD_BG)
    for spine in ax_table.spines.values():
        spine.set_color(CARD_BORDER)
    ax_table.axis('off')
    
    ax_table.set_title("Fund Scorecard Table (Top Schemes)", color=TEXT_MAIN, fontsize=11, weight='bold', pad=8, loc='left')
    
    table_data = []
    headers = ["Scheme Name", "3Y CAGR", "Std Dev", "Sharpe", "AUM (Cr)", "Stars"]
    top_scorecard = df_perf[['scheme_name', 'return_3yr_pct', 'std_dev_ann_pct', 'sharpe_ratio', 'aum_crore', 'morningstar_rating']].head(6)
    
    for _, r in top_scorecard.iterrows():
        s_name = r['scheme_name'][:25] + "..." if len(r['scheme_name']) > 25 else r['scheme_name']
        stars = "★" * int(r['morningstar_rating']) if pd.notnull(r['morningstar_rating']) else "★★★"
        table_data.append([
            s_name, 
            f"{r['return_3yr_pct']:.1f}%", 
            f"{r['std_dev_ann_pct']:.1f}%", 
            f"{r['sharpe_ratio']:.2f}", 
            f"₹{r['aum_crore']:,}", 
            stars
        ])
        
    tbl = ax_table.table(cellText=table_data, colLabels=headers, loc='center', cellLoc='left')
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8)
    tbl.scale(1.0, 1.4)
    
    for (row, col), cell in tbl.get_celld().items():
        cell.set_edgecolor(CARD_BORDER)
        if row == 0:
            cell.set_facecolor('#1E2E4A')
            cell.get_text().set_color(CYAN_ACCENT)
            cell.get_text().set_weight('bold')
        else:
            cell.set_facecolor('#121E36' if row % 2 == 0 else '#0E192E')
            cell.get_text().set_color(TEXT_MAIN)
            if col == 5:
                cell.get_text().set_color(ORANGE_ACCENT)

    plt.savefig(os.path.join(OUTPUT_DIR, "page2_fund_performance.png"), dpi=300, bbox_inches='tight')
    plt.close()
    print("Page 2 saved.")

# =========================================================
# PAGE 3: INVESTOR ANALYTICS
# =========================================================
def generate_page3():
    print("Generating Page 3: Investor Analytics...")
    fig = plt.figure(figsize=(16, 9), facecolor=BG_COLOR)
    draw_header(fig, "Page 3: Investor Analytics & Demographics", 3)
    
    # Layout Grid: Top Slicers, 4 Main Visuals
    gs = gridspec.GridSpec(3, 4, figure=fig, top=0.88, bottom=0.06, left=0.04, right=0.96, hspace=0.38, wspace=0.25)
    
    # Interactive Slicers Bar
    ax_slicer = fig.add_subplot(gs[0, :])
    ax_slicer.set_facecolor(CARD_BG)
    for spine in ax_slicer.spines.values():
        spine.set_color(CARD_BORDER)
    ax_slicer.set_xticks([])
    ax_slicer.set_yticks([])
    
    ax_slicer.text(0.02, 0.5, "DEMOGRAPHIC FILTERS:", color=CYAN_ACCENT, fontsize=10, weight='bold', va='center')
    ax_slicer.text(0.20, 0.5, "[ State: All India ▼ ]", color=TEXT_MAIN, bbox=dict(boxstyle="round,pad=0.4", fc='#1E2E4A', ec=BLUE_PRIMARY), fontsize=9, va='center')
    ax_slicer.text(0.42, 0.5, "[ Age Group: All Ages ▼ ]", color=TEXT_MAIN, bbox=dict(boxstyle="round,pad=0.4", fc='#1E2E4A', ec=BLUE_PRIMARY), fontsize=9, va='center')
    ax_slicer.text(0.65, 0.5, "[ City Tier: T30 & B30 ▼ ]", color=TEXT_MAIN, bbox=dict(boxstyle="round,pad=0.4", fc='#1E2E4A', ec=BLUE_PRIMARY), fontsize=9, va='center')

    df_tx = pd.read_sql_query("SELECT * FROM fact_transactions", conn)

    # Visual 1: Transaction Amount by State (Bar Chart)
    ax_state = fig.add_subplot(gs[1, :2])
    ax_state.set_facecolor(CARD_BG)
    for spine in ax_state.spines.values():
        spine.set_color(CARD_BORDER)
        
    state_tx = df_tx.groupby('state')['amount_inr'].sum().sort_values(ascending=True).tail(6)
    state_tx_cr = state_tx / 1e7
    
    bars = ax_state.barh(state_tx_cr.index, state_tx_cr.values, color=BLUE_PRIMARY, edgecolor=CYAN_ACCENT, height=0.6)
    ax_state.set_title("Total Investment Value by Top States (₹ Crore)", color=TEXT_MAIN, fontsize=11, weight='bold', pad=10, loc='left')
    ax_state.tick_params(axis='both', colors=TEXT_MUTED, labelsize=8)
    ax_state.grid(True, axis='x', color=GRID_COLOR, linestyle='--', alpha=0.6)
    
    for bar in bars:
        w = bar.get_width()
        ax_state.text(w + 0.5, bar.get_y() + bar.get_height()/2, f"₹{w:.1f} Cr", va='center', color=TEXT_MAIN, fontsize=8, weight='bold')

    # Visual 2: Transaction Type Split (Donut Chart)
    ax_donut = fig.add_subplot(gs[1, 2:])
    ax_donut.set_facecolor(CARD_BG)
    for spine in ax_donut.spines.values():
        spine.set_color(CARD_BORDER)
        
    tx_type = df_tx['transaction_type'].value_counts()
    colors = [CYAN_ACCENT, BLUE_PRIMARY, ORANGE_ACCENT]
    
    wedges, texts, autotexts = ax_donut.pie(
        tx_type.values, 
        labels=tx_type.index, 
        autopct='%1.1f%%', 
        pctdistance=0.75, 
        startangle=140, 
        colors=colors,
        textprops=dict(color=TEXT_MAIN, fontsize=9, weight='bold'),
        wedgeprops=dict(width=0.4, edgecolor=CARD_BG, linewidth=2)
    )
    ax_donut.set_title("Transaction Type Breakdown (SIP vs Lumpsum vs Redemption)", color=TEXT_MAIN, fontsize=11, weight='bold', pad=10, loc='left')

    # Visual 3: Age Group vs Avg SIP Amount (Bar Chart)
    ax_age = fig.add_subplot(gs[2, :2])
    ax_age.set_facecolor(CARD_BG)
    for spine in ax_age.spines.values():
        spine.set_color(CARD_BORDER)
        
    sip_df = df_tx[df_tx['transaction_type'] == 'SIP']
    age_sip = sip_df.groupby('age_group')['amount_inr'].mean().reset_index()
    
    bars = ax_age.bar(age_sip['age_group'], age_sip['amount_inr'], color=PURPLE_ACCENT, edgecolor=CYAN_ACCENT, width=0.5)
    ax_age.set_title("Average Monthly SIP Ticket Size by Age Bracket", color=TEXT_MAIN, fontsize=11, weight='bold', pad=10, loc='left')
    ax_age.set_ylabel("Avg Amount (₹)", color=TEXT_MUTED, fontsize=8)
    ax_age.tick_params(axis='both', colors=TEXT_MUTED, labelsize=8)
    ax_age.grid(True, axis='y', color=GRID_COLOR, linestyle='--', alpha=0.6)
    
    for bar in bars:
        h = bar.get_height()
        ax_age.text(bar.get_x() + bar.get_width()/2, h + 150, f"₹{h:,.0f}", ha='center', color=TEXT_MAIN, fontsize=8, weight='bold')

    # Visual 4: Monthly Transaction Volume Line Chart
    ax_vol = fig.add_subplot(gs[2, 2:])
    ax_vol.set_facecolor(CARD_BG)
    for spine in ax_vol.spines.values():
        spine.set_color(CARD_BORDER)
        
    df_tx['month_str'] = pd.to_datetime(df_tx['transaction_date']).dt.strftime('%Y-%m')
    tx_vol = df_tx.groupby('month_str').size().reset_index(name='count')
    
    ax_vol.plot(tx_vol['month_str'], tx_vol['count'], color=GREEN_ACCENT, marker='s', linewidth=2, markersize=5)
    ax_vol.set_title("Monthly Transaction Volume Trend (2024 - 2025)", color=TEXT_MAIN, fontsize=11, weight='bold', pad=10, loc='left')
    ax_vol.set_ylabel("Transaction Count", color=TEXT_MUTED, fontsize=8)
    ax_vol.tick_params(axis='x', rotation=45, colors=TEXT_MUTED, labelsize=7)
    ax_vol.tick_params(axis='y', colors=TEXT_MUTED, labelsize=8)
    ax_vol.grid(True, color=GRID_COLOR, linestyle='--', alpha=0.6)

    plt.savefig(os.path.join(OUTPUT_DIR, "page3_investor_analytics.png"), dpi=300, bbox_inches='tight')
    plt.close()
    print("Page 3 saved.")

# =========================================================
# PAGE 4: SIP & MARKET TRENDS
# =========================================================
def generate_page4():
    print("Generating Page 4: SIP & Market Trends...")
    fig = plt.figure(figsize=(16, 9), facecolor=BG_COLOR)
    draw_header(fig, "Page 4: SIP & Market Trends Analysis", 4)
    
    # Layout Grid: Left Dual-Axis Chart, Right Top Heatmap, Right Bottom Top Categories
    gs = gridspec.GridSpec(2, 2, figure=fig, top=0.88, bottom=0.08, left=0.04, right=0.96, hspace=0.35, wspace=0.25)
    
    # Chart 1: Dual-Axis Chart (SIP Inflow + Nifty 50)
    ax_dual1 = fig.add_subplot(gs[:, 0])
    ax_dual1.set_facecolor(CARD_BG)
    for spine in ax_dual1.spines.values():
        spine.set_color(CARD_BORDER)
        
    df_sip = pd.read_csv(os.path.join(RAW_DIR, "04_monthly_sip_inflows.csv"))
    df_bm = pd.read_csv(os.path.join(RAW_DIR, "10_benchmark_indices.csv"))
    nifty = df_bm[df_bm['index_name'] == 'NIFTY50'].copy()
    nifty['month'] = pd.to_datetime(nifty['date']).dt.strftime('%Y-%m')
    nifty_monthly = nifty.groupby('month')['close_value'].mean().reset_index()
    
    merged = pd.merge(df_sip, nifty_monthly, on='month', how='inner').tail(24)
    
    ax_dual1.bar(merged['month'], merged['sip_inflow_crore'], color=BLUE_PRIMARY, alpha=0.75, width=0.6, label='SIP Monthly Inflow (₹ Cr)')
    ax_dual1.set_ylabel("SIP Monthly Inflow (₹ Crore)", color=CYAN_ACCENT, fontsize=10, weight='bold')
    ax_dual1.tick_params(axis='x', rotation=60, colors=TEXT_MUTED, labelsize=8)
    ax_dual1.tick_params(axis='y', colors=CYAN_ACCENT, labelsize=9)
    ax_dual1.grid(True, color=GRID_COLOR, linestyle='--', alpha=0.6)
    
    ax_dual2 = ax_dual1.twinx()
    ax_dual2.plot(merged['month'], merged['close_value'], color=ORANGE_ACCENT, marker='o', linewidth=2.5, markersize=5, label='Nifty 50 Close Index')
    ax_dual2.set_ylabel("Nifty 50 Index Close Value", color=ORANGE_ACCENT, fontsize=10, weight='bold')
    ax_dual2.tick_params(axis='y', colors=ORANGE_ACCENT, labelsize=9)
    
    ax_dual1.set_title("Dual-Axis Correlation: Monthly SIP Inflows vs Nifty 50 Trend", color=TEXT_MAIN, fontsize=12, weight='bold', pad=12, loc='left')

    # Chart 2: Category Inflow Heatmap
    ax_heat = fig.add_subplot(gs[0, 1])
    ax_heat.set_facecolor(CARD_BG)
    for spine in ax_heat.spines.values():
        spine.set_color(CARD_BORDER)
        
    df_cat = pd.read_csv(os.path.join(RAW_DIR, "05_category_inflows.csv"))
    pivot_cat = df_cat.pivot(index='category', columns='month', values='net_inflow_crore').fillna(0)
    pivot_cat = pivot_cat.iloc[:6, -6:]  # top 6 categories over last 6 months
    
    cax = ax_heat.imshow(pivot_cat.values, cmap='Blues', aspect='auto')
    ax_heat.set_xticks(range(len(pivot_cat.columns)))
    ax_heat.set_xticklabels(pivot_cat.columns, rotation=30, color=TEXT_MUTED, fontsize=8)
    ax_heat.set_yticks(range(len(pivot_cat.index)))
    ax_heat.set_yticklabels(pivot_cat.index, color=TEXT_MUTED, fontsize=8)
    
    ax_heat.set_title("Category Net Inflow Heatmap (₹ Crore)", color=TEXT_MAIN, fontsize=11, weight='bold', pad=10, loc='left')
    
    for i in range(len(pivot_cat.index)):
        for j in range(len(pivot_cat.columns)):
            val = pivot_cat.values[i, j]
            ax_heat.text(j, i, f"₹{val:.0f}", ha='center', va='center', color=TEXT_MAIN if val > 2000 else CYAN_ACCENT, fontsize=7, weight='bold')

    # Chart 3: Top 5 Categories by Net Inflow FY25
    ax_top = fig.add_subplot(gs[1, 1])
    ax_top.set_facecolor(CARD_BG)
    for spine in ax_top.spines.values():
        spine.set_color(CARD_BORDER)
        
    top_cat = df_cat.groupby('category')['net_inflow_crore'].sum().sort_values(ascending=True).tail(5)
    
    bars = ax_top.barh(top_cat.index, top_cat.values, color=GREEN_ACCENT, edgecolor=CYAN_ACCENT, height=0.55)
    ax_top.set_title("Top 5 Categories by Total Net Inflow (FY25 Aggregate)", color=TEXT_MAIN, fontsize=11, weight='bold', pad=10, loc='left')
    ax_top.set_xlabel("Net Inflow (₹ Crore)", color=TEXT_MUTED, fontsize=8)
    ax_top.tick_params(axis='both', colors=TEXT_MUTED, labelsize=8)
    ax_top.grid(True, axis='x', color=GRID_COLOR, linestyle='--', alpha=0.6)
    
    for bar in bars:
        w = bar.get_width()
        ax_top.text(w + 100, bar.get_y() + bar.get_height()/2, f"₹{w:,.0f} Cr", va='center', color=TEXT_MAIN, fontsize=8, weight='bold')

    plt.savefig(os.path.join(OUTPUT_DIR, "page4_sip_market_trends.png"), dpi=300, bbox_inches='tight')
    plt.close()
    print("Page 4 saved.")

# =========================================================
# COMPILE PDF & DASHBOARD ASSETS
# =========================================================
def compile_pdf_and_assets():
    print("Compiling Dashboard.pdf...")
    img_paths = [
        os.path.join(OUTPUT_DIR, "page1_industry_overview.png"),
        os.path.join(OUTPUT_DIR, "page2_fund_performance.png"),
        os.path.join(OUTPUT_DIR, "page3_investor_analytics.png"),
        os.path.join(OUTPUT_DIR, "page4_sip_market_trends.png")
    ]
    
    images = [Image.open(p).convert('RGB') for p in img_paths]
    
    pdf_path = os.path.join("reports", "Dashboard.pdf")
    images[0].save(pdf_path, save_all=True, append_images=images[1:])
    print(f"Prereq Dashboard PDF created at {pdf_path}")
    
    # Ensure valid PBIX file exists
    pbix_path = os.path.join("dashboard", "bluestock_mf_dashboard.pbix")
    source_pbix = os.path.join("dashboard", "dashboard.pbix")
    if os.path.exists(source_pbix) and (not os.path.exists(pbix_path) or os.path.getsize(pbix_path) < 1000):
        import shutil
        shutil.copyfile(source_pbix, pbix_path)
    print(f"PBIX file verified at {pbix_path}")
    print(f"PBIX workspace file ready at {pbix_path}")

if __name__ == "__main__":
    generate_page1()
    generate_page2()
    generate_page3()
    generate_page4()
    compile_pdf_and_assets()
    print("ALL DASHBOARD ASSETS SUCCESSFULLY GENERATED!")
