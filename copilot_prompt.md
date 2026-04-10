# Copilot Build Prompt — Prototype AI-Based Electricity Theft Detection System

## Overview
Build a prototype AI-based electricity theft detection system using mock data first. The system must be context-aware and use parameters like temperature, load shedding, and religious calendar.

---

## Core Idea
Electricity usage depends on context:
- Temperature
- Time
- Load shedding
- Religious/festival periods

Detect theft by comparing:
Actual Usage vs Expected Usage (context-aware)

---

## Features to Include

### Usage Data
- user_id
- timestamp
- electricity_usage_kwh
- consumer_type

### Weather
- temperature
- humidity
- season

### Grid Context
- load_shedding_flag
- load_shedding_duration

### Social Context
- religious_event_flag
- event_name
- holiday_flag

---

## Derived Features
- expected_usage
- usage_deviation
- rolling_avg
- temp_usage_correlation
- peer_usage_ratio

---

## Mock Data Rules

### Normal
- temperature ↑ → usage ↑
- load shedding → usage ↓
- festivals → pattern shift

### Theft
- low usage during high temperature
- flat usage pattern
- inconsistent with peers

---

## Modeling

### Step 1
Rule-based detection

### Step 2
Random Forest

### Step 3
XGBoost

---

## Decision Logic

IF temp high AND usage low → suspicious  
IF load shedding → reduce suspicion  
Combine ML + rules

---

## Project Structure
- data_generation
- features
- models
- rules
- api
- dashboard

---

## Steps
1. Generate mock data
2. Feature engineering
3. Train models
4. Build API
5. Build dashboard

---

## Coding Rules
- modular code
- clear naming
- no hardcoding
- reproducible

---

## Goal
Prototype system that is:
- explainable
- modular
- ready for real dataset later
