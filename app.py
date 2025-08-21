from flask import Flask, render_template, request, redirect, url_for, jsonify
import math
import json
from datetime import datetime

app = Flask(__name__)

def calculate_sip(monthly_sip, annual_return_pct, step_up_pct, inflation_pct, years):
    """
    Monthly contributions at month-end are assumed.
    We simulate month-by-month for high clarity (works for step-up).
    Returns overall results plus per-year breakdown.
    """

    monthly_rate = annual_return_pct / 100.0 / 12.0
    total_months = int(years * 12)
    step_up_factor = step_up_pct / 100.0
    inflation_factor = inflation_pct / 100.0

    # Simulate no-step-up (constant monthly)
    fv_no_step = 0.0
    invested_no_step = 0.0
    monthly_base = monthly_sip

    # Simulate with step-up (monthly increases each year)
    fv_step = 0.0
    invested_step = 0.0

    # For year-wise snapshots
    year_breakdown = []
    # We'll produce snapshots at the end of each year (1..years)
    fv_no = 0.0
    fv_w_step = 0.0

    # Month-by-month simulation
    for month in range(1, total_months + 1):
        # which year (0-index)
        year_index = (month - 1) // 12
        # No-step-up: monthly is constant
        fv_no = fv_no * (1 + monthly_rate) + monthly_base
        invested_no_step += monthly_base

        # Step-up: monthly increases at start of each year by step_up_pct
        monthly_this_year = monthly_base * ((1 + step_up_factor) ** year_index)
        fv_w_step = fv_w_step * (1 + monthly_rate) + monthly_this_year
        invested_step += monthly_this_year

        # at year boundary, capture year snapshot
        if month % 12 == 0:
            year_number = (month // 12)
            # nominal future value at this year end
            nominal_no = fv_no
            nominal_step = fv_w_step
            # inflation adjusted (real) value at this year end
            real_no = nominal_no / ((1 + inflation_factor) ** year_number)
            real_step = nominal_step / ((1 + inflation_factor) ** year_number)
            year_breakdown.append({
                "year": year_number,
                "invested_no_step": round(invested_no_step, 2),
                "fv_no_step": round(nominal_no, 2),
                "real_no_step": round(real_no, 2),
                "invested_with_step": round(invested_step, 2),
                "fv_with_step": round(nominal_step, 2),
                "real_with_step": round(real_step, 2),
            })

    # Final totals
    fv_no_step = fv_no
    fv_step = fv_w_step

    results = {
        "monthly_sip": monthly_sip,
        "annual_return_pct": annual_return_pct,
        "step_up_pct": step_up_pct,
        "inflation_pct": inflation_pct,
        "years": years,
        "total_months": total_months,
        "no_step": {
            "invested": round(monthly_base * total_months, 2),
            "future_value": round(fv_no_step, 2),
            "real_future_value": round(fv_no_step / ((1 + inflation_factor) ** years), 2),
            "returns": round(fv_no_step - monthly_base * total_months, 2)
        },
        "with_step": {
            "invested": round(invested_step, 2),
            "future_value": round(fv_step, 2),
            "real_future_value": round(fv_step / ((1 + inflation_factor) ** years), 2),
            "returns": round(fv_step - invested_step, 2)
        },
        "year_breakdown": year_breakdown,
        "generated_at": datetime.utcnow().isoformat() + "Z"
    }

    return results

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/results', methods=['POST'])
def results():
    # parse form values (simple validation)
    try:
        monthly_sip = float(request.form.get('monthly_sip', 1000))
        annual_return_pct = float(request.form.get('annual_return_pct', 12))
        step_up_pct = float(request.form.get('step_up_pct', 0))
        inflation_pct = float(request.form.get('inflation_pct', 4))
        years = int(request.form.get('years', 10))
    except Exception as e:
        # on parsing error, redirect to main (in real app show message)
        return redirect(url_for('index'))

    results = calculate_sip(monthly_sip, annual_return_pct, step_up_pct, inflation_pct, years)
    # Pass JSON strings for easy consumption in template JS
    return render_template('results.html', data=json.dumps(results))

# API route (optional) - returns JSON
@app.route('/api/calculate', methods=['POST'])
def api_calculate():
    payload = request.get_json()
    monthly_sip = float(payload.get('monthly_sip', 1000))
    annual_return_pct = float(payload.get('annual_return_pct', 12))
    step_up_pct = float(payload.get('step_up_pct', 0))
    inflation_pct = float(payload.get('inflation_pct', 4))
    years = int(payload.get('years', 10))
    results = calculate_sip(monthly_sip, annual_return_pct, step_up_pct, inflation_pct, years)
    return jsonify(results)

if __name__ == '__main__':
    app.run(debug=True)
