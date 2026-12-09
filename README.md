# IT Helpdesk Ticket Analysis

Analysis of 5,000 IT service desk tickets to find common issues,
resolution times, SLA breaches and peak workload times.

## Tools Used
Python, Pandas, NumPy, Matplotlib

## Process
1. Loaded 5,000 ticket records from CSV
2. Cleaned data: removed 30 tickets with missing category and checked duplicates (4,970 remaining)
3. Calculated resolution time and SLA breach for each ticket
4. Analyzed issue types, resolution time, SLA, escalation and peak times
5. Visualized results with Matplotlib

## Questions Answered
1. Which issues are most common?
2. How long does each issue type take to resolve?
3. How many tickets breached the SLA?
4. Which issues are escalated to L2 most often?
5. When are the busiest days and hours?

## Charts
![Tickets by Category](1_tickets_by_category.png)
![Average Resolution Time](2_avg_resolution_time.png)
![SLA Breach](3_sla_breach.png)
![Escalation](4_escalation.png)
![Tickets by Day](5_tickets_by_day.png)
![Tickets by Hour](6_tickets_by_hour.png)

## Key Insights
- Password reset and account locked issues make up ~40% of all tickets.
  A self-service password reset portal could greatly reduce L1 workload.
- Overall SLA breach rate is 15.1%. Network issues breach SLA the most (37.3%).
- 18.1% of tickets are escalated to L2. Laptop/Hardware issues are escalated
  most (60%), followed by Network issues (47.6%).
- Monday is the busiest day (1,081 tickets) and 8–10 AM is the peak time.
  More L1 agents should be scheduled on Monday mornings.

## How to Run
pip install pandas matplotlib numpy
python helpdesk_analysis.py

## Note
Dataset is simulated, modeled on typical IT service desk tickets.
