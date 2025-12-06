# Reliability and Timeout Features

## Overview

Added robust timeout logic, retry mechanisms, progress tracking, and error handling to ensure reliable execution of tower location scripts.

## Features Added

### 1. Timeout Handler (`utils/timeout_handler.py`)

#### Timeout Decorator
- `@with_timeout(timeout_seconds, default_return, operation_name)`
- Automatically times out operations after specified duration
- Returns default value on timeout instead of crashing
- Works on both Unix (signal-based) and Windows (threading-based)

#### Retry with Backoff
- `@retry_with_backoff(max_retries, initial_delay, max_delay, exponential_base)`
- Automatically retries failed operations
- Exponential backoff between retries
- Configurable retry limits and delays

#### Safe Execute
- `safe_execute(func, default_return, operation_name, timeout, max_retries)`
- Combines timeout and retry logic
- Returns tuple: (result, success_flag)
- Handles all exceptions gracefully

#### Timed Operation Context Manager
- `with timed_operation(operation_name, log_level)`
- Automatically logs start/end times
- Tracks execution duration
- Logs failures with timing information

### 2. Progress Tracker (`utils/progress_tracker.py`)

#### Checkpoint System
- Saves progress at each step
- Allows resuming from checkpoints
- Saves DataFrames to CSV for recovery
- Tracks completed and failed steps

#### Features
- `save_checkpoint(step_name, data, metadata)` - Save step progress
- `load_checkpoint_data(step_name)` - Load saved data
- `mark_step_completed(step_name)` - Mark step as done
- `mark_step_failed(step_name, error)` - Track failures
- `is_step_completed(step_name)` - Check completion status
- `get_progress_summary()` - Get overall progress

### 3. Updated Main Script

#### Timeout Configurations
```python
TIMEOUTS = {
    'load_towers': 300,      # 5 minutes
    'fetch_external': 600,   # 10 minutes
    'match_sources': 900,    # 15 minutes
    'identify_gaps': 1800,   # 30 minutes
    'enrich_locations': 1200, # 20 minutes
    'validate_data': 600,    # 10 minutes
    'generate_reports': 1800, # 30 minutes
}
```

#### Step-by-Step Protection
Each step now has:
- Timeout protection
- Retry logic (where appropriate)
- Progress checkpointing
- Fallback mechanisms
- Detailed timing logs

#### Resume Capability
- Script can resume from last checkpoint
- Skips completed steps automatically
- Continues from where it left off

## Usage Examples

### Basic Timeout
```python
@with_timeout(300, default_return=pd.DataFrame(), operation_name="Load Data")
def load_data():
    # Long-running operation
    return pd.read_csv("large_file.csv")
```

### Retry with Backoff
```python
@retry_with_backoff(max_retries=3, initial_delay=1.0, operation_name="API Call")
def fetch_from_api():
    # Operation that might fail
    return requests.get(url).json()
```

### Safe Execute
```python
result, success = safe_execute(
    lambda: expensive_operation(),
    default_return=[],
    operation_name="Expensive Operation",
    timeout=600,
    max_retries=2
)

if success:
    process(result)
else:
    use_fallback()
```

### Progress Tracking
```python
tracker = ProgressTracker(checkpoint_dir)

# Save checkpoint
tracker.save_checkpoint('step1', data_df)

# Check if step completed
if tracker.is_step_completed('step1'):
    skip_step()

# Resume from checkpoint
if checkpoint_data := tracker.load_checkpoint_data('step1'):
    use_checkpoint_data(checkpoint_data)
```

### Timed Operation
```python
with timed_operation("Processing Data"):
    # Your code here
    process_large_dataset()
# Automatically logs: "✓ Completed: Processing Data in 45.23s"
```

## Benefits

1. **Reliability**: Scripts won't hang indefinitely
2. **Resumability**: Can continue from checkpoints
3. **Visibility**: Clear timing and progress information
4. **Fault Tolerance**: Graceful handling of failures
5. **Performance Monitoring**: Track which steps take longest
6. **Data Safety**: Checkpoints ensure no data loss

## Error Handling Strategy

1. **Timeout**: Operation times out → Return default/fallback
2. **Retry**: Operation fails → Retry with backoff
3. **Checkpoint**: Save progress before risky operations
4. **Fallback**: Use cached/previous data if new fetch fails
5. **Continue**: Skip failed optional steps, continue with core

## Checkpoint Directory Structure

```
data/outputs/tower_locations/checkpoints/
├── progress_checkpoint.json          # Overall progress
├── load_towers_checkpoint.csv        # Step 1 data
├── match_sources_checkpoint.csv      # Step 3 data
├── identify_gaps_checkpoint.csv      # Step 4 data
└── enrich_locations_checkpoint.csv   # Step 5 data
```

## Monitoring

The script now logs:
- Start/end times for each step
- Duration of each operation
- Timeout warnings (when >80% of timeout used)
- Retry attempts
- Checkpoint saves/loads
- Success/failure status

## Best Practices

1. **Set realistic timeouts** based on data size
2. **Use checkpoints** for long-running operations
3. **Enable resume** for production runs
4. **Monitor logs** for timeout warnings
5. **Adjust timeouts** if operations consistently take >80% of limit

