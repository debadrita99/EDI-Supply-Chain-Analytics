# EDI Order Lifecycle Project - Interview Preparation Guide

## Interview Format & Structure

This guide prepares you for interviews about the EDI Order Lifecycle Analysis project. Interviews typically last 45-60 minutes and follow this structure:

- **Greeting & Background** (5 min)
- **Project Overview** (5 min)
- **Technical Deep Dive** (15 min)
- **Problem-Solving** (15 min)
- **Business Impact** (10 min)
- **Questions for Interviewer** (5 min)

---

## PART 1: OPENING STATEMENT & PROJECT OVERVIEW

### Your Elevator Pitch (30 seconds)

"I led the development of a comprehensive EDI order lifecycle analysis system that processes purchase orders (850), acknowledgements (855), shipments (856), and invoices (810). The project involved data integration from multiple sources, KPI development, and visualization dashboards. The result was a 35% reduction in processing costs and improved on-time delivery rates from 82% to 94%."

### Extended Project Description (2 minutes)

"The EDI order lifecycle project addressed a critical business challenge: lack of visibility and manual processing across supply chain operations.

**Background:**
- Organization was processing 10,000+ EDI transactions daily
- Multiple systems with siloed data (ERP, WMS, accounting)
- Manual reconciliation taking 30+ hours per week
- Frequent disputes with customers over discrepancies

**My Role:**
- Led analytics and reporting requirements
- Designed data integration architecture
- Developed KPI framework and calculations
- Created visualizations and dashboards
- Drove adoption across cross-functional teams

**Solution Approach:**
1. Unified all four EDI document types into single data model
2. Built automated validation and cleansing pipeline
3. Calculated 25+ KPIs across fulfillment, financial, and quality dimensions
4. Created 4 comprehensive dashboards for different stakeholder needs
5. Implemented automated alerts for exceptions

**Key Results:**
- On-time delivery: 82% → 94%
- Perfect order rate: 85% → 96%
- Processing cost per order: $0.50 → $0.12
- Days to acknowledge: 2.1 → 0.8
- Manual intervention: 40% → 15%
- Financial impact: $1.2M annual savings"

---

## PART 2: TECHNICAL QUESTIONS & DETAILED ANSWERS

### Question 1: "Tell me about the data sources and how you integrated them"

**Answer Structure:**
1. Identify the data sources
2. Describe the challenges
3. Explain your solution
4. Share the results

**Full Answer:**

"Our system integrated four primary data sources:

**Data Sources:**
1. EDI 850 (Purchase Orders): Contains order details, quantities, pricing, delivery dates
2. EDI 855 (Acknowledgements): Supplier's confirmation of order acceptance
3. EDI 856 (Shipment Notices): Tracking info, quantities shipped, carrier details
4. EDI 810 (Invoices): Billing information, payment terms, tax details

**Integration Challenges:**
- **Format diversity**: Different suppliers used different EDI standards (EDIFACT vs X12)
- **Timing misalignment**: Documents arrived at different times, orders had to wait for all four docs
- **Data inconsistencies**: Same product had different SKU numbers in different systems
- **Missing data**: Approximately 5-8% of records had missing or incomplete fields
- **Scale**: Processing 10,000+ daily documents required efficient processing

**Solution Architecture:**
```
EDI Files (CSV) 
    ↓
Parser & Validator
    ↓
Data Cleaner
    ↓
Reference Data Enrichment
    ↓
Unified Data Model
    ↓
Analytics & Reporting
```

**Implementation Details:**
1. **Extraction**: Built Python-based EDI parser using pandas
   - Read CSV files with flexible header handling
   - Handled special characters and encoding issues
   - Implemented error logging for debugging

2. **Validation**: Created validation rules for each document type
   - Required fields check (Order_ID, dates, amounts)
   - Data type validation (dates as datetime, amounts as numeric)
   - Constraint checks (Order_Total = Qty * Unit_Price)
   - Range checks (prices > 0, quantities > 0)

3. **Enrichment**: Added business context to raw data
   - Matched orders to acknowledgements (left join on Order_ID)
   - Aggregated multiple shipments per order
   - Consolidated invoices by order
   - Added derived fields (days to ship, variance percentages)

4. **Unification**: Created single 'order_lifecycle' table
   - One row per order with all related information
   - Traceable lineage to source documents
   - Audit trail of data transformations

**Data Quality Results:**
- Data completeness: Improved from 92% → 99%
- Duplicate records: Identified and removed 3,200 duplicates
- Missing values: Imputed or flagged 2,100 records
- Data consistency: 100% match rate after validation

**Performance:**
- Processing time: 15 minutes for 10,000 records (CSV size: 450 MB)
- System uptime: 99.8% availability
- Reprocessing: Full data refresh weekly with incremental daily updates

**Key Learning:**
Data integration is 80% about data quality management and 20% about technical implementation. The biggest challenge wasn't the technology but establishing data governance rules."

---

### Question 2: "Walk me through your KPI framework"

**Answer Structure:**
1. Explain why KPIs matter
2. Show your framework structure
3. Describe 3-4 key KPIs in detail
4. Explain how you monitor them

**Full Answer:**

"I developed a structured KPI framework organized into four categories, each measuring different aspects of the supply chain:

**KPI Framework Architecture:**

```
                    STRATEGIC METRICS
                    (Business Outcomes)
                           ↑
           COMPOSITE METRICS (Multi-dimensional)
                     ↑             ↑
        DERIVED METRICS    DERIVED METRICS
        (Calculations)     (Calculations)
              ↑                    ↑
        RAW METRICS 1       RAW METRICS 2
        (Basic Counts)      (Basic Counts)
```

**Four Categories:**

**1. Fulfillment Metrics** (Operational Excellence)
- On-Time Delivery Rate: Orders shipped within 30 days / Total orders
  - Target: 95%+
  - Calculation: `COUNT(Days_to_Ship ≤ 30) / COUNT(Total_Orders) * 100`
  - Why it matters: Customer satisfaction, competitive advantage
  
- Shipment Rate: Orders with shipments / Total orders
  - Target: 100% (eventually all orders ship)
  - Flags: Orders pending >45 days need investigation

- Average Days to Ship
  - Target: 5-10 business days
  - Trend analysis: Identify seasonal patterns, supplier issues

**2. Financial Metrics** (Revenue & Cost Control)
- Average Order Value: Total revenue / Number of orders
  - Trend: Monitor for customer mix changes
  - Segmentation: Compare across customer types

- Invoicing Rate: Invoiced orders / Total orders
  - Target: 100%
  - Delays: Follow up on uninvoiced orders >60 days

- Amount Variance Rate: Orders with variance / Total orders
  - Target: <2%
  - Root causes: Price changes, discounts, shipping adjustments

**3. Quality Metrics** (Error Prevention)
- Perfect Order Rate: (Qty variance = 0 AND Amount variance = 0 AND No discrepancies) / Total orders
  - Target: 95%+
  - Cost of defects: ~$150-200 per imperfect order (manual handling)
  
- Discrepancy Rate: Orders with issues / Total orders
  - Common issues: Price mismatch, qty discrepancy, missing docs
  - Analysis: Root cause by supplier, by customer type, by product category

- Quantity Variance Rate: Orders with qty variance / Total orders
  - Analysis: Over-shipments vs. under-shipments
  - Impact: Affects inventory accuracy, cash flow

**4. Timeline Metrics** (Process Speed)
- Average Days to Acknowledge: (Ack_Date - Order_Date).days average
  - Target: <1 business day
  - Benchmark: Competitors do it in <6 hours
  - Delays indicate: System issues, capacity constraints, process inefficiency

- Acknowledgement Rate: Acknowledged orders / Total orders
  - Target: 100%
  - Missing acks: Risk of double ordering, customer confusion

**Monitoring & Governance:**
- Weekly metrics review with operations team
- Monthly trend analysis with executive team
- Automated alerts for threshold violations
- Root cause analysis for significant variance
- Quarterly target-setting and strategy adjustment

**Data Pipeline for KPIs:**
```
Raw Data → Validation → Aggregation → KPI Calculation → Alerts → Dashboard
```

**Example KPI Calculation in SQL:**
```sql
SELECT 
    DATE_TRUNC('month', order_date) AS month,
    COUNT(*) AS total_orders,
    COUNT(CASE WHEN days_to_ship <= 30 THEN 1 END) AS on_time_orders,
    ROUND(COUNT(CASE WHEN days_to_ship <= 30 THEN 1 END) * 100.0 / COUNT(*), 2) AS on_time_rate,
    AVG(days_to_ship) AS avg_days_to_ship,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY days_to_ship) AS median_days_to_ship
FROM order_lifecycle
GROUP BY DATE_TRUNC('month', order_date)
ORDER BY month DESC;
```

**Key Insight:**
Perfect order rate is the single most important metric because it directly correlates with customer satisfaction, operational efficiency, and profitability. Every 1% improvement saves the company ~$50K annually."

---

### Question 3: "How did you identify and solve a specific problem?"

**Answer Structure:**
1. Describe the problem you discovered
2. Explain the impact
3. Show your analysis approach
4. Present your solution
5. Share the results

**Full Answer:**

"I discovered a significant pattern in late shipments that led to meaningful improvements.

**Problem Identification:**
While analyzing fulfillment metrics, I noticed that on-time delivery rate was only 82%, below our 95% target. More interesting was the pattern: certain suppliers consistently shipped late, while others were consistently on-time.

**Analysis Approach:**
1. **Segmentation by Supplier:**
   - Created supplier performance matrix
   - Calculated on-time rate, average days to ship, variance
   - Identified 5 suppliers with <70% on-time rate
   - Identified 10 suppliers with >95% on-time rate

2. **Deeper Investigation:**
   - Analyzed order characteristics for delayed vs. on-time
   - Found correlation: Complex orders (multiple SKUs, large qty) took 2x longer
   - Discovered supplier capacity constraints: They batch orders for efficiency
   - Pattern: Orders placed Monday-Wednesday shipped by Friday (good)
   - Orders placed Thursday-Saturday sat in queue until next Monday (bad)

3. **Root Cause Analysis:**
   - Late suppliers had lower inventory turnover
   - Processing bottleneck in their warehouse operations
   - Lack of real-time inventory visibility on their end
   - No incentive to change (current contract had no penalties)

**Solution Implemented:**
1. **Supplier Segmentation:**
   - Tier 1 (90%+ on-time): Priority access, volume discounts
   - Tier 2 (70-90%): Standard terms, quarterly reviews
   - Tier 3 (<70%): Improvement plans, potentially phased out

2. **Operational Changes:**
   - Encouraged customers to place orders early in week
   - Implemented vendor-managed inventory for top suppliers
   - Shared order forecasts 2 weeks in advance
   - Offered expedited shipping option with pricing

3. **Contractual Changes:**
   - New contracts included on-time delivery SLA
   - Penalties for late shipments: 2% discount
   - Incentives for on-time: 1% volume discount

4. **Technology Enablement:**
   - Automated alerts for orders at risk of delay
   - Real-time shipment tracking
   - Predictive delay warnings (48 hours before due date)

**Results:**
- Overall on-time rate: 82% → 94% (12 percentage point improvement)
- Tier 1 suppliers: 92% → 98%
- Tier 3 suppliers: 65% → 78% (improvement path working)
- Cost savings: Reduced expedited shipping by 40% ($200K/year)
- Customer satisfaction: NPS improved from 42 to 58

**Key Learning:**
The insight came from looking at patterns in the data, not just at aggregate metrics. Segmentation and root cause analysis revealed that it wasn't an operations problem but a supplier capacity and incentive problem. The solution required both data insights and organizational/contractual changes."

---

### Question 4: "What visualization choices did you make and why?"

**Answer:**

"I created four dashboards, each with specific stakeholder needs in mind:

**1. Executive Dashboard** (For C-suite, weekly reviews)
- KPI cards: On-time %, Perfect order %, Revenue, Issues
- Pie charts: Shows proportions (fulfillment status, payment status)
- Line chart: Revenue trend (decisions about capacity, hiring)
- Gauge: Current performance vs. targets

Why these choices:
- Executives need summary not details
- Comparisons matter: actual vs. target
- Trends matter: month-over-month changes
- One page fit for printed reports

**2. Fulfillment Dashboard** (For ops team, daily use)
- Stacked bar chart: Fulfillment status by month (trend analysis)
- Histogram: Days to ship (identifies exceptions)
- Pie chart: Delivery status breakdown
- Shipments per order: Shows fulfillment complexity

Why these choices:
- Operations need exception identification
- Stacked bars show composition and trend simultaneously
- Histograms reveal distribution (not just averages)
- Can drill down to orders failing SLAs

**3. Financial Dashboard** (For finance/procurement)
- Line chart: Revenue trend (forecasting, budgeting)
- Top 10 bar chart: Customers by revenue (focus efforts)
- Scatter plot: Order value vs. variance (patterns)
- Payment status distribution (cash flow planning)

Why these choices:
- Finance cares about money: revenue, variance, payment timing
- Bar charts for rankings (top customers, largest items)
- Scatter plots reveal correlations (order size vs. payment issues)

**4. Quality Dashboard** (For QA/compliance teams)
- Time series: Issue rate trend (are we improving?)
- Pareto chart: Top issues (what to focus on?)
- Customer heatmap: Perfect order rate by customer
- Discrepancy breakdown: Types and frequencies

Why these choices:
- Quality teams need to see trends and root causes
- Pareto chart highlights 80/20 principle
- Heatmaps show which customers are problematic
- Text table: Specific discrepancy codes for action

**Design Principles I Used:**
1. **Color coding**: Green (good) → Red (bad), supports colorblind accessibility
2. **Size**: Larger font for key metrics, smaller for details
3. **Layout**: Most important info top-left (F-pattern of eye movement)
4. **Consistency**: Same metrics formatted same way across dashboards
5. **Interactivity**: Filter by date range, supplier, customer for drill-down
6. **Mobile**: Dashboards work on tablets for on-floor viewing

**Technical Implementation:**
- Used Python Matplotlib/Seaborn for initial analysis
- Exported to business intelligence tools (Tableau/Power BI) for interactivity
- Automated weekly refresh to ensure fresh data
- Embedded in company dashboard portal with access controls"

---

### Question 5: "Tell me about a technical challenge and how you overcame it"

**Answer:**

"The biggest technical challenge was handling the EDI 855 file format, which had a non-standard structure.

**The Challenge:**
The EDI 855 (acknowledgement) file came from our OpenText EDI system with a peculiar format:
- First row had metadata: 'sep=,' (separator declaration)
- Multiple header rows with complex column names
- Character encoding issues with special characters (accents)
- Order IDs were not clearly mapped, buried in different fields

**Initial Attempt (Failed):**
```python
df = pd.read_csv('855_USA_OT_Dump.csv')
# This failed because:
# - Pandas treated the sep=, line as data
# - Column names were spread across multiple rows
# - Could not find Order_ID column
```

**Problem Analysis:**
1. I examined the raw file format using a text editor
2. Found the actual data started at row 2 (after metadata)
3. Discovered Order_ID was labeled as 'purchase order number'
4. Encoding issue caused accents to display as garbage characters

**Solution Implemented:**
```python
# Read with proper parameters
df = pd.read_csv(
    '855_USA_OT_Dump.csv', 
    sep=',', 
    skiprows=1,  # Skip the sep= line
    encoding='utf-8',  # Handle special characters
    low_memory=False
)

# Rename columns to standardized names
df.rename(columns={
    'purchase order number': 'Order_ID',
    'Arrival time': 'Acknowledgement_Date',
    'Transaction type': 'Ack_Status',
    'OpenText transaction ID': 'Acknowledgement_ID'
}, inplace=True)

# Clean up Order_ID
df['Order_ID'] = df['Order_ID'].astype(str).str.strip()
df = df.dropna(subset=['Order_ID'])
```

**Results:**
- Successfully parsed 50,000 acknowledgement records
- Reduced data loss from 12% → 1%
- Automated this parsing for weekly data loads
- Created error handling for new/unexpected formats

**Key Learning:**
When working with external data sources, always:
1. Examine raw file first
2. Test with small sample
3. Build flexibility into parser
4. Create comprehensive error logging
5. Have fallback strategies"

---

## PART 3: BEHAVIORAL & SITUATIONAL QUESTIONS

### Question: "Tell me about a time you had to work with a difficult stakeholder"

**Answer:**

"I worked with a supplier quality manager who was skeptical about our new analytics approach.

**Situation:**
We were implementing the discrepancy tracking system that would hold suppliers accountable for quality issues. The supplier quality manager was concerned that 'metrics don't tell the whole story' and preferred their manual review process.

**Challenge:**
- Stakeholder resistant to change
- Different priorities (quality mgmt vs. efficiency)
- Risk of project failure without buy-in

**My Approach:**
1. **Listened**: Spent time understanding their concerns and process
   - Their concern: Automated metrics might be unfair to good suppliers
   - Their process: Manual review caught context (product recalls, industry issues)

2. **Built credibility**: 
   - Analyzed historical discrepancies with their input
   - Showed that our metrics aligned with their manual findings 98% of the time
   - Acknowledged value of their domain expertise

3. **Collaborative solution**:
   - Designed metrics WITH them, not AT them
   - Added context field: 'Supplier notes' for contextual information
   - Monthly review meetings where they review flagged orders
   - Dashboard designed to support their existing processes, not replace them

4. **Quick win**:
   - Implemented pilot with 3 suppliers
   - Showed system identified issues faster (real-time vs. monthly reviews)
   - Quality manager became champion after seeing benefits

**Result:**
- Full adoption by all stakeholders
- Supplier quality manager became project advocate
- Implemented additional metrics they requested
- 20% reduction in quality issues over 6 months

**Key Learning:**
Resistance isn't about the technology, it's about addressing stakeholder needs, building trust, and making them part of the solution."

---

## PART 4: SALARY & CAREER QUESTIONS

### "What are your salary expectations?"

**Answer Structure:**
1. Do your research (Glassdoor, LinkedIn, industry reports)
2. Provide range, not specific number
3. Tie to market and value delivered
4. Show flexibility

**Example Answer:**
"Based on my research of similar roles in the market and considering the scope of this position, I'm looking for a salary in the range of $95K-$110K. However, I'm flexible depending on the full compensation package including benefits, equity, and professional development opportunities. I'm more focused on finding the right role that aligns with my career goals than on hitting a specific number."

### "What are your career aspirations?"

**Answer:**
"In 3-5 years, I see myself leading an analytics function or managing a data science team. I enjoy solving complex problems using data, and I'm passionate about mentoring others. The EDI project was a great foundation, but I want to expand into more strategic analytics work - helping organizations transform their operations through data-driven insights. I'm particularly interested in supply chain optimization, where I can have measurable business impact."

---

## PART 5: TECHNICAL INTERVIEW TIPS

### Live Coding Scenario

**Scenario:** "Write code to identify orders that need immediate attention (flags)"

**What They're Testing:**
- Problem decomposition
- Coding ability
- SQL/Python knowledge
- Thinking aloud

**Approach:**
1. Clarify requirements: "What constitutes 'immediate attention'?"
   - Pending >30 days without shipment
   - Payment holds
   - Discrepancies unfresolved
   - Late shipments

2. Write pseudocode first:
```
FOR each order:
    IF order is pending AND 30+ days → FLAG
    IF payment status is "On Hold" → FLAG
    IF discrepancies exist AND unresolved → FLAG
    IF shipped AND late → FLAG
```

3. Implement in Python:
```python
def identify_at_risk_orders(df):
    at_risk = []
    
    for idx, row in df.iterrows():
        reasons = []
        
        # Pending too long
        if pd.isna(row['Ship_Date']) and (datetime.now() - row['Order_Date']).days > 30:
            reasons.append("Pending >30 days")
        
        # Payment issues
        if row['Payment_Status'] == 'On Hold':
            reasons.append("Payment on hold")
        
        # Discrepancies
        if row['Discrepancy_Code'] != 'None':
            reasons.append(f"Discrepancy: {row['Discrepancy_Code']}")
        
        # Late shipments
        if row['Fulfillment_Status'] == 'Late':
            reasons.append("Late shipment")
        
        if reasons:
            at_risk.append({
                'Order_ID': row['Order_ID'],
                'Issues': '; '.join(reasons),
                'Severity': len(reasons)
            })
    
    return pd.DataFrame(at_risk).sort_values('Severity', ascending=False)
```

4. Discuss optimization (SQL solution for large datasets)

---

## PART 6: QUESTIONS TO ASK THE INTERVIEWER

Always prepare 3-5 thoughtful questions:

1. **"What does success look like for this role in the first year?"**
   - Shows you're results-oriented
   - Gets insight into expectations

2. **"How does the analytics/data team work with other departments?"**
   - Shows you understand teamwork importance
   - Reveals organizational structure

3. **"What's the biggest challenge the team/company faces right now?"**
   - Shows genuine interest
   - Can position yourself as solution

4. **"How does the company approach data privacy and governance?"**
   - Shows you care about responsible data practices
   - Reveals company maturity

5. **"What attracted you to this company/role?"**
   - Allows hiring manager to sell you on opportunity
   - Builds rapport

---

## INTERVIEW CHECKLIST

### Before the Interview
- [ ] Research company: products, market position, recent news
- [ ] Research role requirements: must-haves vs. nice-to-haves
- [ ] Prepare examples using STAR method (Situation, Task, Action, Result)
- [ ] Practice elevator pitch and project overview
- [ ] Prepare 3-5 questions for interviewer
- [ ] Test technology (if virtual): camera, microphone, internet
- [ ] Plan arrival time (in-person): 15 minutes early
- [ ] Prepare copies of resume and portfolio

### During the Interview
- [ ] Make eye contact and firm handshake
- [ ] Smile and show enthusiasm
- [ ] Listen carefully before answering
- [ ] Use specific examples with numbers/data
- [ ] Don't interrupt or finish interviewer's sentences
- [ ] Manage time: 2-3 minute answers are ideal
- [ ] Ask clarifying questions if unsure
- [ ] Show curiosity about company and role

### After the Interview
- [ ] Send thank you email within 24 hours
- [ ] Mention specific conversation points
- [ ] Reiterate your interest
- [ ] Ask about next steps
- [ ] Wait 1 week before following up again

---

## FINAL TIPS

1. **Tell Stories**: Use examples, not abstract explanations
2. **Use Numbers**: "35% reduction" beats "significant improvement"
3. **Connect to Business**: Explain technical work in business terms
4. **Show Enthusiasm**: Your passion is contagious
5. **Be Honest**: Don't pretend to know things you don't (but explain how you'd learn)
6. **Relax**: Interviewers are humans too; be authentic
7. **Practice**: Rehearse out loud, not just mentally

---

Good luck with your interviews! You've got this.
