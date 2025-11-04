# Google Gemini API Information

## API Limits (Free Tier)

### Gemini 1.5 Flash (What we're using)

**Rate Limits:**
- **15 requests per minute (RPM)**
- **1 million tokens per minute (TPM)**
- **1,500 requests per day (RPD)**

**What this means for you:**
- You can generate **~1,500 captions per day** for free
- About **62 captions per hour**
- Perfect for testing and moderate usage

### Pricing (if you exceed free tier)

**Gemini 1.5 Flash:**
- Input: $0.075 per 1 million tokens
- Output: $0.30 per 1 million tokens
- **Very affordable!**

## How to Get Your API Key

1. Go to: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy your API key
4. Add to `.env` file:
   ```
   GOOGLE_API_KEY=your_api_key_here
   ```

## Features We're Using

✅ **Image Analysis** - Gemini can see and understand images
✅ **Text Generation** - Creates natural, human-like captions
✅ **Multi-modal** - Combines image + text understanding
✅ **Fast** - Gemini 1.5 Flash is optimized for speed

## Why Gemini 1.5 Flash?

- **Fast**: 2-3x faster than other models
- **Cheap**: Most cost-effective option
- **Smart**: Great at understanding images and context
- **Reliable**: Google's infrastructure

## Comparison with Groq

| Feature | Groq (Old) | Google Gemini (New) |
|---------|-----------|---------------------|
| **Free Tier** | Limited | 1,500 requests/day |
| **Image Support** | ❌ No | ✅ Yes (native) |
| **Speed** | Very Fast | Fast |
| **Quality** | Good | Excellent |
| **Reliability** | Good | Excellent |
| **Cost** | Free only | Free + Paid tiers |

## Best Practices

1. **Cache results** when possible
2. **Batch requests** if generating multiple captions
3. **Monitor usage** in Google Cloud Console
4. **Use Flash model** for speed (what we're using)
5. **Upgrade to Pro** only if you need more requests

## Links

- **API Keys**: https://makersuite.google.com/app/apikey
- **Documentation**: https://ai.google.dev/docs
- **Pricing**: https://ai.google.dev/pricing
- **Quota Dashboard**: https://console.cloud.google.com/apis/api/generativelanguage.googleapis.com/quotas
