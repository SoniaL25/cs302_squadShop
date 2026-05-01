#!/bin/bash
set -e  # Exit on error

echo "🚀 Starting payment-service environment: $APP_ENV"

# Load environment variables if .env exists
if [ -f .env ]; then
  export $(grep -v '^#' .env | grep -v '^$' | xargs)
fi

# Webhook ID file for persistence across container restarts
WEBHOOK_ID_FILE="/tmp/webhook_id.txt"

# Cleanup handler for all exit scenarios
CLEANED_UP=false
cleanup() {
  if [ "$CLEANED_UP" = "true" ]; then
    return
  fi
  CLEANED_UP=true
  
  echo "🧹 Cleaning up..."
  
  # Try to get webhook ID from variable or file
  local webhook_id="$WEBHOOK_ID"
  if [ -z "$webhook_id" ] && [ -f "$WEBHOOK_ID_FILE" ]; then
    webhook_id=$(cat "$WEBHOOK_ID_FILE" 2>/dev/null)
  fi
  
  if [ -n "$webhook_id" ]; then
    echo "Deleting webhook ID $webhook_id ..."
    curl -s -X DELETE "$ESCROW_BASE_URL/2017-09-01/customer/me/webhook/$webhook_id" \
      -u "$ESCROW_EMAIL:$ESCROW_APIKEY" \
      -H "Content-Type: application/json" || true
    echo "✅ Webhook deleted."
    # Remove the webhook ID file
    rm -f "$WEBHOOK_ID_FILE"
  else
    echo "⚠️ No webhook ID found to delete"
  fi
  
  # Kill tunnel process if running
  if [ -n "$TUNNEL_PID" ]; then
    echo "🔌 Stopping Cloudflare tunnel..."
    kill $TUNNEL_PID 2>/dev/null || true
    echo "✅ Tunnel stopped."
  fi
  pkill -P $$ || true
}

# Trap multiple signals to ensure cleanup
trap cleanup SIGINT SIGTERM SIGQUIT EXIT

# Also cleanup any existing webhook on startup
if [ -f "$WEBHOOK_ID_FILE" ]; then
  OLD_WEBHOOK_ID=$(cat "$WEBHOOK_ID_FILE")
  echo "🧹 Found existing webhook ID $OLD_WEBHOOK_ID, cleaning up..."
  curl -s -X DELETE "$ESCROW_BASE_URL/2017-09-01/customer/me/webhook/$OLD_WEBHOOK_ID" \
    -u "$ESCROW_EMAIL:$ESCROW_APIKEY" \
    -H "Content-Type: application/json" || true
  rm -f "$WEBHOOK_ID_FILE"
fi

# Determine base URL
if [ "$APP_ENV" = "local" ]; then
  echo "🔗 Starting Cloudflare tunnel for localhost:$PORT ..."
  cloudflared tunnel --url "http://localhost:$PORT" --no-autoupdate > /tmp/cloudflared.log 2>&1 &
  TUNNEL_PID=$!

  echo "⏳ Waiting for tunnel to start..."
  for i in {1..120}; do
    # Check for multiple possible patterns
    if grep -E "(trycloudflare\.com|https://.*\.trycloudflare\.com)" /tmp/cloudflared.log 2>/dev/null; then
      BASE_URL=$(grep -oE 'https://[a-zA-Z0-9-]+\.trycloudflare\.com' /tmp/cloudflared.log | head -1)
      if [ -n "$BASE_URL" ]; then
        break
      fi
    fi
    # Also check for "Your quick Tunnel" message
    if grep -q "Your quick Tunnel" /tmp/cloudflared.log 2>/dev/null; then
      BASE_URL=$(grep -oE 'https://[a-zA-Z0-9-]+\.trycloudflare\.com' /tmp/cloudflared.log | head -1)
      if [ -n "$BASE_URL" ]; then
        break
      fi
    fi
    sleep 2
  done

  if [ -z "$BASE_URL" ]; then
    echo "❌ Failed to get tunnel URL after 4 minutes"
    echo "📋 Full cloudflared log:"
    cat /tmp/cloudflared.log
    echo "🔄 Trying to extract URL manually..."
    # Try alternative extraction methods
    BASE_URL=$(cat /tmp/cloudflared.log | grep -oE 'https://[a-zA-Z0-9-]+\.trycloudflare\.com' | tail -1)
    if [ -n "$BASE_URL" ]; then
      echo "✅ Found URL manually: $BASE_URL"
    else
      exit 1
    fi
  fi
  echo "✅ Tunnel URL: $BASE_URL"

else
  BASE_URL="${DEPLOYED_BASE_URL:-https://api.yourdomain.com}"
  echo "🌐 Using deployed base URL: $BASE_URL"
fi

# Register webhook
WEBHOOK_TARGET="$BASE_URL/$ESCROW_WEBHOOK_SUFFIX"
echo "📬 Registering webhook: $WEBHOOK_TARGET"

REGISTER_RESPONSE=$(curl -s "$ESCROW_BASE_URL/2017-09-01/customer/me/webhook" \
  -X POST \
  -u "$ESCROW_EMAIL:$ESCROW_APIKEY" \
  -H "Content-Type: application/json" \
  -d "{\"url\":\"$WEBHOOK_TARGET\"}")

WEBHOOK_ID=$(echo "$REGISTER_RESPONSE" | grep -oP '"id":\s*\K\d+' | head -1 || true)

# if [ -n "$WEBHOOK_ID" ]; then
#   echo "✅ Webhook registered successfully (ID=$WEBHOOK_ID)"
#   # Save webhook ID to file for cleanup persistence
#   echo "$WEBHOOK_ID" > "$WEBHOOK_ID_FILE"
# else
#   echo "⚠️ Failed to register webhook, response below:"
#   echo "$REGISTER_RESPONSE"
#   echo "🛑 Cannot proceed without webhook registration"
#   exit 1
# fi

if [ -n "$WEBHOOK_ID" ]; then
  echo "✅ Webhook registered successfully (ID=$WEBHOOK_ID)"
  echo "$WEBHOOK_ID" > "$WEBHOOK_ID_FILE"
else
  echo "⚠️ Failed to register webhook, response below:"
  echo "$REGISTER_RESPONSE"

  # ✅ Check if webhook already exists
  if echo "$REGISTER_RESPONSE" | grep -q "already exists"; then
    echo "⚠️ Webhook already exists — continuing startup anyway."
  else
    echo "🛑 Cannot proceed without webhook registration"
    exit 1
  fi
fi

# Start Spring Boot
echo "🚀 Starting Spring Boot on port $PORT ..."
java -jar app.jar \
  --app.environment="$APP_ENV" \
  --tunnel.url="$BASE_URL" \
  --server.port="$PORT" &

JAVA_PID=$!

# Wait for Java process and handle signals
wait $JAVA_PID
cleanup