# 🔧 Add RPC Function to Supabase

## Issue
The chart visualization is failing because we need a database function to properly join patient parameters with test dates.

## Solution
Run this SQL in your Supabase SQL Editor:

```sql
-- Function to get patient parameters with test date
CREATE OR REPLACE FUNCTION get_patient_parameters(p_patient_id INTEGER)
RETURNS TABLE (
    param_id INTEGER,
    test_id INTEGER,
    patient_id INTEGER,
    test_date DATE,
    parameter_name TEXT,
    normalized_name TEXT,
    value NUMERIC,
    value_text TEXT,
    unit TEXT,
    ref_min NUMERIC,
    ref_max NUMERIC,
    category TEXT,
    raw_name TEXT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        tp.param_id,
        tp.test_id,
        bt.patient_id,
        bt.test_date,
        tp.parameter_name,
        tp.normalized_name,
        tp.value,
        tp.value_text,
        tp.unit,
        tp.ref_min,
        tp.ref_max,
        tp.category,
        tp.raw_name
    FROM test_parameters tp
    JOIN blood_tests bt ON tp.test_id = bt.test_id
    WHERE bt.patient_id = p_patient_id
    ORDER BY bt.test_date DESC, tp.parameter_name;
END;
$$ LANGUAGE plpgsql;
```

## Steps:

1. Go to your Supabase project: https://supabase.com/dashboard
2. Click on **SQL Editor** in the left sidebar
3. Click **New Query**
4. Paste the SQL above
5. Click **Run** (or press Ctrl+Enter)
6. You should see "Success. No rows returned"

## What This Does:
- Creates a database function that joins `test_parameters` with `blood_tests`
- Returns all parameters for a specific patient with their test dates
- This enables proper chart visualization and parameter filtering

## After Running:
- Refresh your application
- Charts should now work
- Parameters will be properly filtered by patient

✅ **This fixes both issues:**
1. Chart visualization (test_date is now included)
2. Parameter filtering (only shows parameters for specific patient)
