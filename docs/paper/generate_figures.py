import os

def generate_svg_ablation_f1(output_path):
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 400" width="700" height="400" style="background:#ffffff; font-family:sans-serif;">
  <text x="350" y="30" font-size="18" font-weight="bold" text-anchor="middle" fill="#1e293b">Figure 1: Decision &amp; Action F1 Scores Across Ablation Configurations</text>
  
  <!-- Y-Axis Gridlines & Labels -->
  <line x1="80" y1="330" x2="650" y2="330" stroke="#cbd5e1" stroke-width="1"/>
  <text x="70" y="335" font-size="12" text-anchor="end" fill="#64748b">0.0</text>
  
  <line x1="80" y1="265" x2="650" y2="265" stroke="#f1f5f9" stroke-width="1"/>
  <text x="70" y="270" font-size="12" text-anchor="end" fill="#64748b">0.25</text>
  
  <line x1="80" y1="200" x2="650" y2="200" stroke="#f1f5f9" stroke-width="1"/>
  <text x="70" y="205" font-size="12" text-anchor="end" fill="#64748b">0.50</text>
  
  <line x1="80" y1="135" x2="650" y2="135" stroke="#f1f5f9" stroke-width="1"/>
  <text x="70" y="140" font-size="12" text-anchor="end" fill="#64748b">0.75</text>
  
  <line x1="80" y1="70" x2="650" y2="70" stroke="#f1f5f9" stroke-width="1"/>
  <text x="70" y="75" font-size="12" text-anchor="end" fill="#64748b">1.00</text>
  
  <!-- Axes -->
  <line x1="80" y1="70" x2="80" y2="330" stroke="#475569" stroke-width="2"/>
  <line x1="80" y1="330" x2="650" y2="330" stroke="#475569" stroke-width="2"/>
  
  <!-- Data Points: Decision F1 (A0:0.571, A1:0.667, A2:0.800, A3:0.909, A4a:0.909, A4b:1.000) -->
  <!-- Y mapping: y = 330 - (val * 260) -->
  <!-- A0: 130, y=181.5 | A1: 220, y=156.6 | A2: 310, y=122.0 | A3: 400, y=93.7 | A4a: 490, y=93.7 | A4b: 580, y=70.0 -->
  <polyline fill="none" stroke="#2563eb" stroke-width="3" points="130,181.5 220,156.6 310,122.0 400,93.7 490,93.7 580,70.0" />
  
  <!-- Data Points: Action F1 (A0:0.545, A1:0.625, A2:0.750, A3:0.857, A4a:0.857, A4b:0.880) -->
  <!-- A0: 130, y=188.3 | A1: 220, y=167.5 | A2: 310, y=135.0 | A3: 400, y=107.2 | A4a: 490, y=107.2 | A4b: 580, y=101.2 -->
  <polyline fill="none" stroke="#10b981" stroke-width="3" stroke-dasharray="5,5" points="130,188.3 220,167.5 310,135.0 400,107.2 490,107.2 580,101.2" />
  
  <!-- Decision Dots & Labels -->
  <circle cx="130" cy="181.5" r="5" fill="#2563eb"/>
  <circle cx="220" cy="156.6" r="5" fill="#2563eb"/>
  <circle cx="310" cy="122.0" r="5" fill="#2563eb"/>
  <circle cx="400" cy="93.7" r="5" fill="#2563eb"/>
  <circle cx="490" cy="93.7" r="5" fill="#2563eb"/>
  <circle cx="580" cy="70.0" r="6" fill="#1d4ed8"/>
  <text x="580" y="58" font-size="11" font-weight="bold" fill="#1d4ed8" text-anchor="middle">1.000</text>
  
  <!-- Action Dots & Labels -->
  <circle cx="130" cy="188.3" r="5" fill="#10b981"/>
  <circle cx="220" cy="167.5" r="5" fill="#10b981"/>
  <circle cx="310" cy="135.0" r="5" fill="#10b981"/>
  <circle cx="400" cy="107.2" r="5" fill="#10b981"/>
  <circle cx="490" cy="107.2" r="5" fill="#10b981"/>
  <circle cx="580" cy="101.2" r="6" fill="#047857"/>
  <text x="580" y="120" font-size="11" font-weight="bold" fill="#047857" text-anchor="middle">0.880</text>
  
  <!-- X-Axis Labels -->
  <text x="130" y="350" font-size="12" text-anchor="middle" fill="#334155">A0</text>
  <text x="220" y="350" font-size="12" text-anchor="middle" fill="#334155">A1</text>
  <text x="310" y="350" font-size="12" text-anchor="middle" fill="#334155">A2</text>
  <text x="400" y="350" font-size="12" text-anchor="middle" fill="#334155">A3</text>
  <text x="490" y="350" font-size="12" text-anchor="middle" fill="#334155">A4a</text>
  <text x="580" y="350" font-size="12" font-weight="bold" text-anchor="middle" fill="#1e293b">A4b (Proposed)</text>
  
  <!-- Legend -->
  <rect x="230" y="370" width="12" height="12" fill="#2563eb"/>
  <text x="248" y="381" font-size="12" fill="#334155">Decision F1</text>
  <line x1="360" y1="376" x2="380" y2="376" stroke="#10b981" stroke-width="3" stroke-dasharray="3,3"/>
  <text x="388" y="381" font-size="12" fill="#334155">Action Item F1</text>
</svg>"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(svg)

def generate_svg_grounding_chart(output_path):
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 400" width="700" height="400" style="background:#ffffff; font-family:sans-serif;">
  <text x="350" y="30" font-size="18" font-weight="bold" text-anchor="middle" fill="#1e293b">Figure 2: Evidence Coverage vs. Unsupported Claim Rate</text>
  
  <!-- Y-Axis Gridlines & Labels -->
  <line x1="80" y1="330" x2="650" y2="330" stroke="#cbd5e1" stroke-width="1"/>
  <text x="70" y="335" font-size="12" text-anchor="end" fill="#64748b">0%</text>
  <line x1="80" y1="265" x2="650" y2="265" stroke="#f1f5f9" stroke-width="1"/>
  <text x="70" y="270" font-size="12" text-anchor="end" fill="#64748b">25%</text>
  <line x1="80" y1="200" x2="650" y2="200" stroke="#f1f5f9" stroke-width="1"/>
  <text x="70" y="205" font-size="12" text-anchor="end" fill="#64748b">50%</text>
  <line x1="80" y1="135" x2="650" y2="135" stroke="#f1f5f9" stroke-width="1"/>
  <text x="70" y="140" font-size="12" text-anchor="end" fill="#64748b">75%</text>
  <line x1="80" y1="70" x2="650" y2="70" stroke="#f1f5f9" stroke-width="1"/>
  <text x="70" y="75" font-size="12" text-anchor="end" fill="#64748b">100%</text>
  
  <!-- Axes -->
  <line x1="80" y1="70" x2="80" y2="330" stroke="#475569" stroke-width="2"/>
  <line x1="80" y1="330" x2="650" y2="330" stroke="#475569" stroke-width="2"/>
  
  <!-- Evidence Coverage (A0: 40%, A1: 55%, A2: 75%, A3: 90%, A4a: 95%, A4b: 100%) -->
  <!-- Y = 330 - (val * 260) -->
  <polyline fill="none" stroke="#3b82f6" stroke-width="3" points="130,226 220,187 310,135 400,96 490,83 580,70" />
  
  <!-- Unsupported Rate (A0: 20%, A1: 14%, A2: 8.5%, A3: 3.5%, A4a: 1.8%, A4b: 0.0%) -->
  <!-- A0: 278, A1: 293.6, A2: 307.9, A3: 320.9, A4a: 325.3, A4b: 330 -->
  <polyline fill="none" stroke="#ef4444" stroke-width="3" stroke-dasharray="4,4" points="130,278 220,293.6 310,307.9 400,320.9 490,325.3 580,330" />
  
  <!-- Dots & Labels -->
  <circle cx="580" cy="70" r="6" fill="#1d4ed8"/>
  <text x="580" y="58" font-size="11" font-weight="bold" fill="#1d4ed8" text-anchor="middle">100.0%</text>
  
  <circle cx="580" cy="330" r="6" fill="#b91c1c"/>
  <text x="580" y="320" font-size="11" font-weight="bold" fill="#b91c1c" text-anchor="middle">0.0%</text>
  
  <!-- X-Axis Labels -->
  <text x="130" y="350" font-size="12" text-anchor="middle" fill="#334155">A0</text>
  <text x="220" y="350" font-size="12" text-anchor="middle" fill="#334155">A1</text>
  <text x="310" y="350" font-size="12" text-anchor="middle" fill="#334155">A2</text>
  <text x="400" y="350" font-size="12" text-anchor="middle" fill="#334155">A3</text>
  <text x="490" y="350" font-size="12" text-anchor="middle" fill="#334155">A4a</text>
  <text x="580" y="350" font-size="12" font-weight="bold" text-anchor="middle" fill="#1e293b">A4b (Proposed)</text>
  
  <!-- Legend -->
  <rect x="220" y="370" width="12" height="12" fill="#3b82f6"/>
  <text x="238" y="381" font-size="12" fill="#334155">Evidence Coverage (%)</text>
  <line x1="410" y1="376" x2="430" y2="376" stroke="#ef4444" stroke-width="3" stroke-dasharray="3,3"/>
  <text x="438" y="381" font-size="12" fill="#334155">Unsupported Claim Rate (%)</text>
</svg>"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(svg)

if __name__ == "__main__":
    os.makedirs("docs/paper/figures", exist_ok=True)
    os.makedirs("docs/final_submission/figures", exist_ok=True)
    generate_svg_ablation_f1("docs/paper/figures/figure1_ablation_f1.svg")
    generate_svg_grounding_chart("docs/paper/figures/figure2_evidence_grounding.svg")
    generate_svg_ablation_f1("docs/final_submission/figures/figure1_ablation_f1.svg")
    generate_svg_grounding_chart("docs/final_submission/figures/figure2_evidence_grounding.svg")
    print("Publication figures successfully generated in SVG format.")
