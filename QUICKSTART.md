# Quick Start Guide - Dialpad Migration Project

This guide will help you get started with testing the Dialpad API and analyzing the data structure for migration planning.

## Prerequisites

- Python 3.8 or higher
- Dialpad API credentials (API key, secret, and account ID)
- Basic knowledge of Python and APIs

## Step 1: Setup Project

1. **Clone or download the project**
   ```bash
   # If you have git
   git clone <repository-url>
   cd "Dialpad Migration"
   
   # Or just extract the project files to a directory
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the setup script**
   ```bash
   python scripts/setup.py
   ```

## Step 2: Configure API Credentials

1. **Copy the environment template**
   ```bash
   copy config\env_template.txt config\.env
   ```

2. **Edit the .env file** with your actual Dialpad API credentials:
   ```bash
   # Open config/.env in your preferred text editor
   # Replace the placeholder values:
   DIALPAD_API_KEY=your_actual_api_key
   DIALPAD_API_SECRET=your_actual_api_secret
   DIALPAD_ACCOUNT_ID=your_actual_account_id
   ```

## Step 3: Test API Connection

1. **Run the API test script**
   ```bash
   python scripts/test_api.py
   ```

2. **What this script does:**
   - Tests connection to Dialpad API
   - Makes sample calls to key endpoints (users, calls, conferences, recordings)
   - Analyzes response structures and data quality
   - Generates comprehensive reports

3. **Expected output:**
   - Console logs showing API test progress
   - Rich console tables with analysis summary
   - Generated files in `data/exports/`:
     - HTML analysis report
     - JSON metadata file
     - Markdown migration recommendations

## Step 4: Review Results

1. **Check the console output** for immediate insights
2. **Open the HTML report** (`data/exports/analysis_report_*.html`) for detailed analysis
3. **Review migration recommendations** (`data/exports/migration_recommendations_*.md`)

## Step 5: Understand Your Data

The analysis will show you:

- **Data Structure**: How your Dialpad data is organized
- **Data Quality**: Completeness and consistency metrics
- **Relationships**: Potential foreign keys and data dependencies
- **Migration Notes**: Specific recommendations for your data

## Troubleshooting

### Common Issues

1. **Import errors**
   - Ensure you're running from the project root directory
   - Check that all dependencies are installed

2. **API connection failures**
   - Verify your API credentials in `config/.env`
   - Check that your Dialpad account has API access
   - Ensure network connectivity to Dialpad API

3. **Permission errors**
   - Make sure you have write permissions to the `data/` directory
   - Run as administrator if needed (Windows)

### Getting Help

- Check the logs in `data/logs/` for detailed error information
- Review the console output for specific error messages
- Ensure all required environment variables are set

## Next Steps

After successful API testing:

1. **Review the analysis reports** to understand your data structure
2. **Plan your migration strategy** based on the recommendations
3. **Design your target system schema** using the insights gained
4. **Develop migration scripts** for the actual data transfer

## Project Structure

```
Dialpad Migration/
├── config/           # Configuration files
├── src/             # Source code
│   ├── api/         # API client and endpoints
│   ├── utils/       # Utility functions
│   └── migration/   # Migration logic
├── scripts/         # Executable scripts
├── tests/           # Test files
├── data/            # Data storage and exports
└── README.md        # Detailed documentation
```

## Support

For issues or questions:
1. Check the logs in `data/logs/`
2. Review the console output for error messages
3. Ensure all prerequisites are met
4. Verify API credentials and permissions

---

**Note**: This is a testing and analysis tool. The actual migration implementation will be developed based on the insights gained from this analysis phase.
