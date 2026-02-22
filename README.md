# dtc_module5_data-platforms

Module 5 Homework – Data Platforms with Bruin
Question 1 – Bruin Pipeline Structure

Answer:
.bruin.yml and pipeline/ with pipeline.yml and assets/

Explanation:
A valid Bruin project requires:

A root-level .bruin.yml file for project configuration.

A pipeline/ directory.

Inside pipeline/, a pipeline.yml file defining the pipeline.

An assets/ directory containing ingestion, transformation, and reporting logic.

This structure allows Bruin to properly detect and execute the pipeline.

Question 2 – Materialization Strategies

Answer:
time_interval – incremental based on a time column

Explanation:
The time_interval strategy processes data for a specific time window (e.g., monthly NYC taxi data). It deletes and reinserts data for that interval, making it ideal for partitioned time-based pipelines.

Question 3 – Pipeline Variables

Answer:

bruin run --var 'taxi_types=["yellow"]'

Explanation:
Bruin variables are overridden using --var.
Since taxi_types is defined as an array, it must be passed as valid JSON. Wrapping the value in quotes ensures proper CLI parsing.

Question 4 – Running with Dependencies

Answer:

bruin run --select ingestion.trips+

Explanation:
The + selector runs the specified asset (ingestion.trips) and all downstream dependent assets. This ensures the full dependency chain executes after modifying an upstream component.

Question 5 – Quality Checks

Answer:
name: not_null

Explanation:
The not_null quality check ensures that a specified column (e.g., pickup_datetime) never contains NULL values. This enforces data integrity at the asset level.

Question 6 – Lineage and Dependencies

Answer:

bruin lineage

Explanation:
The lineage command visualizes asset dependencies and the pipeline graph, allowing you to understand upstream and downstream relationships.

Question 7 – First-Time Run

Answer:
--full-refresh

Explanation:
The --full-refresh flag forces tables to be rebuilt from scratch. This is necessary when running a pipeline for the first time or when resetting the database state.