# Setting Up Google AI API Key for Testing

To test the `forecast_optimizer` agent with actual API calls, you need to set up your Google AI API key.

## Option 1: Environment Variable (Recommended)

### Set the API key in your current session:
```bash
export GOOGLE_API_KEY="your_actual_api_key_here"
```

### Or add it to your shell profile (~/.zshrc, ~/.bashrc, etc.):
```bash
echo 'export GOOGLE_API_KEY="your_actual_api_key_here"' >> ~/.zshrc
source ~/.zshrc
```

## Option 2: .env File

Create a `.env` file in your project root:
```bash
echo "GOOGLE_API_KEY=your_actual_api_key_here" > .env
```

## Option 3: Direct in Code (Not Recommended for Production)

You can also set it directly in your test script, but this is not secure:
```python
import os
os.environ["GOOGLE_API_KEY"] = "your_actual_api_key_here"
```

## Getting Your Google AI API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the generated key
5. Use it in one of the methods above

## Testing Without API Key

If you don't want to set up the API key right now, you can run the mock test:

```bash
python test_forecast_optimizer_mock.py
```

This will test the agent's configuration and prompt without making actual API calls.

## Testing With API Key

Once you have your API key set up, you can run the full tests:

```bash
# Test the agent's actual responses
python test_forecast_optimizer_simple.py

# Run pytest tests
pytest tests/test_forecast_optimizer.py -v
```

## Troubleshooting

### Error: "Missing key inputs argument"
- Make sure your `GOOGLE_API_KEY` environment variable is set
- Verify the key is valid and has the necessary permissions

### Error: "API key not found"
- Check if the environment variable is properly exported
- Try `echo $GOOGLE_API_KEY` to verify it's set

### Error: "Invalid API key"
- Verify your API key is correct
- Make sure you have access to the Gemini API
- Check if your account has billing set up (if required)

## Security Notes

- Never commit your API key to version control
- Use environment variables or .env files (add .env to .gitignore)
- Rotate your API keys regularly
- Monitor your API usage to avoid unexpected charges 