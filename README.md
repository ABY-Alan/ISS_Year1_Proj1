## IRS-Intelligent-Forest-Biomass-Estimation-and-Decision-Support-System
## SECTION 1 : PROJECT TITLE
![front_page](SystemCode_Clips/front_page.png)
## SECTION 2 : EXECUTIVE SUMMARY
This project has developed an integrated system that combines satellite-based biomass estimation with LLM-powered intelligent agents to support data-driven decision-making in forest carbon monitoring and resource optimization. By leveraging Google Earth Engine and GEDI biomass data, we constructed a robust regression model to predict Aboveground Biomass Density (AGBD) across large regions. The generated biomass maps were used as critical evidence for the pre-warning system's decision-making, assisting governments and environmentalists in formulating strategies for biodiversity protection and environmental management.

To enhance interpretability and accessibility, we designed an LLM-driven agent framework that enables natural language interaction, knowledge-based reasoning, and scenario simulation. The agent integrates specialized tools for data querying and knowledge retrieval, following state-of-the-art principles in multi-agent and retrieval-augmented generation (RAG). This allowed stakeholders to ask complex ecological and policy-related questions in plain English. The system provides not only textual responses but also displays confidence levels and data sources, thereby enhancing the persuasiveness of the information.

The system further incorporated decision automation and deep learning modules. Rule-based classification and time series-based prediction models were implemented to provide actionable recommendations for policymakers and ecologists. An interactive interface built with modern visualization frameworks was developed to seamlessly integrate the accurate answers, LLM-driven chat, and analytical dashboards, ensuring usability by both technical and non-technical users.

By bridging knowledge discovery, cognitive system design, and decision automation, this project has contributed to advancing AI-enabled environmental monitoring and carbon management solutions.

## SECTION 3 : PROJECT CONTRIBUTION
| Official Full Name | Student ID                    | Work Items (Who Did What) |
|--------------------|-------------------------------|---------------------------|
| YIN JUNYAO         | A0329165Y                     | • Index the JSONL catalog in Pinecone and implement RAG retrieval with metadata filters.<br>• Design OpenAI function-calling for intent parsing, tool routing, basic Q&A, and multi-step reasoning. | 
| AI BINGYUE         | A1234567B                     | • Integrate the agent (tools, retrieval, rule engine) into a cohesive backend service.<br>• Build the web UI for chat and map visualizations, presenting evidence-linked answers.   | 
| CHEN JUNYUAN       | A0329396M                     | • Derive hotspot maps and zonal statistics from model outputs; export GeoJSON/CSV artifacts.<br>• Assemble a JSONL catalog recording AOI, years, file paths, and summaries for downstream retrieval.  | 
| LI BOHAO           | A0329503H                     | • Build a Smile Random Forest in Google Earth Engine to predict AGBD over the defined AOI.<br>• Validate and export annual biomass rasters (COG GeoTIFFs) with basic diagnostics.| 
## SECTION 4 : VIDEO OF SYSTEM MODELLING & USE CASE DEMO

| Resource name | Download Link |
|---------|----------|
| High Level System Design |  [Google Drive Download](https://drive.google.com/file/d/1G46w7ZHvXOdrL4Hq4nuVXvVU-oofJ1rw/view?usp=sharing) |
| Business Promotion |  [Google Drive Download](https://drive.google.com/file/d/1-MPnlRV7p_XOnJB3UEumVNOzus7nLItq/view?usp=sharing) |


## SECTION 5 : USER GUIDE
<div>
  
**`Refer to appendix <Installation and User Guide> in project report at Github Folder: ProjectReport`**

</div>

## SECTION 6 : PROJECT REPORT
<div>
  
**`Refer to project report at Github Folder: ProjectReport`**

</div>

### Table of Contents

1. **Executive Summary**

2. **Business Case and Market Research**
   - 2.1 Background
   - 2.2 Limitations of traditional approaches
   - 2.3 Market demand

3. **Model and System Design**
   - 3.1 Overall Architecture Design
   - 3.2 Data Layer
   - 3.3 Model Layer
   - 3.4 Decision support Layer
   - 3.5 Visualization and Agent Design

4. **System Development and Implementation**
   - 4.1 Data Acquisition and Preprocessing
   - 4.2 Regression Modeling and Validation
   - 4.3 Agent Development
   - 4.4 Decision-Making Module Implementation
   - 4.5 System Integration and Development
   - 4.6 Testing

5. **Findings and Discussion**

**Declaration**

**Appendix**
- Proposal
- System Functionality Mapping Table
- Installation and User Guide

## SECTION 7 : MISCELLANEOUS
<div>
  
**`Refer to Github Folder: Miscellaneous`**

</div>
