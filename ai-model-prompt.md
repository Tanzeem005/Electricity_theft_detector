Here are the exact project assumptions and configuration details. Use these unless a later instruction overrides them.

# 1) Mock Data Structure

Use **CSV** as the primary format for the prototype.
Also keep the code able to export JSON later if needed, but all initial pipelines should read/write CSV.

## Main file
Create one main dataset file like:

`data/mock/mock_meter_data.csv`

Each row should represent **one consumer at one timestamp**.

## Recommended columns

### Identity and time
- `consumer_id` : string, e.g. `C0001`
- `timestamp` : datetime
- `area_id` : string
- `transformer_id` : string
- `consumer_type` : categorical  
  Allowed values: `residential`, `commercial`, `industrial`

### Electricity and meter data
- `usage_kwh` : float
- `voltage` : float
- `current` : float
- `power_factor` : float

### Weather/context
- `temperature_c` : float
- `humidity_percent` : float
- `season` : categorical
- `month` : int
- `day_of_week` : int
- `hour_of_day` : int
- `weekend_flag` : int (0/1)
- `peak_hour_flag` : int (0/1)

### Grid/load shedding
- `load_shedding_flag` : int (0/1)
- `load_shedding_duration_minutes` : int
- `scheduled_outage_flag` : int (0/1)
- `transformer_supply_estimate_kwh` : float
- `area_total_billed_usage_kwh` : float
- `supply_demand_gap_kwh` : float

### Religious/social/calendar
- `religious_event_flag` : int (0/1)
- `religious_event_name` : string
- `holiday_flag` : int (0/1)
- `festival_period_flag` : int (0/1)
- `ramadan_flag` : int (0/1)
- `eid_period_flag` : int (0/1)
- `friday_prayer_time_flag` : int (0/1)

### Labels and metadata
- `theft_injected_flag` : int (0/1)
- `label` : int  
  `0 = normal`, `1 = suspicious/theft-like`

## Derived features to create later in feature engineering
Do not store all of these in the raw generator initially unless useful, but the feature pipeline must create:
- `historical_average_usage`
- `rolling_7_day_avg_usage`
- `rolling_7_day_std_usage`
- `expected_usage`
- `usage_deviation`
- `percentage_deviation`
- `peer_group_avg_usage`
- `peer_usage_ratio`
- `temp_usage_sensitivity`
- `rolling_temp_usage_correlation`
- `abrupt_drop_flag`
- `flatline_usage_flag`
- `suspicious_low_usage_in_hot_weather_flag`

# 2) Time Granularity

Use **hourly data** for the prototype.

That means:
- one record per consumer per hour
- this is better than daily data because it captures:
  - peak hours
  - load shedding windows
  - religious event timing
  - more realistic anomaly patterns

# 3) Sample Data Volume

Start with this default mock data size:

- **300 consumers**
- **90 days**
- **24 hourly records per day**

Approximate record count:

`300 × 90 × 24 = 648,000 rows`

If runtime becomes heavy, support a smaller development mode:
- 50 consumers
- 30 days
- about 36,000 rows

So implement config presets:
- `small`
- `medium`
- `full_prototype`

Use:
- `small` for quick testing
- `full_prototype` as default final mock dataset

# 4) Mock Data Behavior Rules

## Normal consumers
Generate realistic behavior such that:
- temperature increase usually increases residential usage
- commercial users peak during business hours
- industrial users are more stable
- load shedding reduces usage during outage periods
- Ramadan and Eid can shift household usage timing
- Friday prayer time may slightly reduce certain commercial/residential loads depending on hour
- weekends alter normal patterns
- seasonal variation exists

## Theft-like consumers
Inject suspicious patterns such as:
- lower-than-expected usage during high temperature
- suppressed peak-hour usage
- flatlined usage over long windows
- repeated sudden drops without outage
- low usage compared with similar users in same area
- area/transformer mismatch support signal
- abnormal under-reporting during high-demand festival periods

Make theft injection configurable:
- theft ratio default: `12%`
- severity levels: `low`, `medium`, `high`

# 5) Configuration Details

Create a central config file, for example:

`src/utils/config.py`

Use simple Python config objects or dataclasses. No need for production secrets management yet.

## 5.1 Data generation config
Set defaults:
- random seed: `42`
- number of consumers: `300`
- number of days: `90`
- frequency: `hourly`
- theft ratio: `0.12`
- temperature base range: `18°C to 38°C`
- humidity range: `40 to 95`
- consumer type distribution:
  - residential: `70%`
  - commercial: `20%`
  - industrial: `10%`

## 5.2 Model training config
Start with these:

### Random Forest
- `n_estimators=200`
- `max_depth=12`
- `min_samples_split=10`
- `min_samples_leaf=4`
- `class_weight='balanced'`
- `random_state=42`


## 5.3 Data preprocessing steps
Use this exact order:
1. load CSV
2. parse timestamps
3. sort by consumer_id and timestamp
4. create calendar features
5. create rolling features
6. create expected usage feature
7. create deviation features
8. create peer comparison features
9. encode categorical columns
10. split train/test
11. train model
12. evaluate
13. save artifacts

## 5.4 Train/test split
Use:
- train: `70%`
- validation: `15%`
- test: `15%`

Prefer a **time-aware split** if practical.
If implementation gets too complex, use stratified split for classification, but time-aware is preferred.

# 6) Expected Usage Logic

Create an explainable expected-usage estimator.

For the prototype, expected usage can initially be built using:
- consumer historical average
- hour-of-day effect
- temperature effect
- consumer type effect
- load shedding adjustment
- religious/festival adjustment

So conceptually:

`expected_usage = base_profile + temperature_effect + time_effect + consumer_type_effect - outage_effect + festival_adjustment`

This does not need to be a perfect physics model. It just needs to be consistent and explainable.



# 8) Frontend / Dashboard Configuration

Use **Streamlit** for the first prototype.

Dashboard should have these sections:
1. dataset overview
2. usage trends
3. temperature vs usage
4. actual vs expected usage
5. suspicious cases table
6. model metrics
7. feature importance
8. context overlays:
   - load shedding
   - Ramadan/Eid/festival periods

Do not over-design the UI. Clarity first.

# 9) Database Settings

For the initial prototype:
- **No real database is required**
- use CSV files for input/output
- optionally use SQLite later if needed

So for now:
- skip PostgreSQL setup
- skip database connection strings
- keep the architecture ready for later DB integration

# 10) Output Expectations

Training should generate the following outputs:

## Saved model artifacts
Store in:
`artifacts/models/`

Files:
- `random_forest_model.pkl`
- `xgboost_model.pkl`

## Preprocessing artifacts
Store in:
`artifacts/preprocessors/`

Files such as:
- encoders
- feature column list
- scaler if used

## Reports
Store in:
`artifacts/reports/`

Generate:
- classification report
- confusion matrix image
- ROC curve image
- feature importance plot
- metrics JSON

## Predictions
Store in:
`artifacts/predictions/`

Generate:
- scored CSV with:
  - `consumer_id`
  - `timestamp`
  - `prediction_label`
  - `theft_probability`
  - `risk_score`
  - `explanation`

# 11) Explanation Output Format

For each flagged record, generate a human-readable explanation string.

Example:
- "Usage is 42% below expected despite high temperature and no load shedding."
- "Consumer usage is significantly lower than peer average in the same area."
- "Weak rolling correlation between temperature and consumption detected."

