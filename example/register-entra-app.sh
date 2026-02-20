#!/bin/bash

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
else
    echo "❌ Error: .env file not found"
    exit 1
fi

# Verify that APP_URL is configured
if [ -z "$APP_URL" ]; then
    echo "❌ Error: APP_URL not configured in .env"
    echo "Run first: ./deploy.sh"
    exit 1
fi

echo "🔐 Registering application in Entra ID..."

# Create App Registration
APP_DISPLAY_NAME="$CONTAINER_APP_NAME"
REDIRECT_URI="https://$(echo $APP_URL | sed 's|https://||')/.auth/login/aad/callback"

echo "📝 Creating App Registration: $APP_DISPLAY_NAME"
echo "📝 Redirect URI: $REDIRECT_URI"

# Create App Registration with a simpler approach
APP_ID=$(az ad app create \
    --display-name "$APP_DISPLAY_NAME" \
    --sign-in-audience AzureADMyOrg \
    --query appId -o tsv 2>&1)

if [ -z "$APP_ID" ] || [[ "$APP_ID" == *"ERROR"* ]]; then
    echo "❌ Error creating App Registration: $APP_ID"
    exit 1
fi

echo "✅ App Registration created with ID: $APP_ID"

# Configure web platform and redirect URI
echo "📝 Configuring web platform..."
az ad app update \
    --id $APP_ID \
    --web-redirect-uris "$REDIRECT_URI" \
    --enable-id-token-issuance true

echo "✅ App Registration created: $APP_ID"

# Create Service Principal
echo "📝 Creating Service Principal..."
az ad sp create --id $APP_ID

# Create Client Secret
echo "🔑 Creating Client Secret..."
CLIENT_SECRET=$(az ad app credential reset \
    --id $APP_ID \
    --append \
    --display-name "Container App Auth" \
    --query password -o tsv)

if [ -z "$CLIENT_SECRET" ]; then
    echo "❌ Error creating Client Secret"
    exit 1
fi

echo "✅ Client Secret created"

# Update .env with credentials
echo "💾 Updating .env with credentials..."

if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    sed -i '' "s|ENTRA_CLIENT_ID=.*|ENTRA_CLIENT_ID=$APP_ID|g" .env
    sed -i '' "s|ENTRA_CLIENT_SECRET=.*|ENTRA_CLIENT_SECRET=$CLIENT_SECRET|g" .env
else
    # Linux
    sed -i "s|ENTRA_CLIENT_ID=.*|ENTRA_CLIENT_ID=$APP_ID|g" .env
    sed -i "s|ENTRA_CLIENT_SECRET=.*|ENTRA_CLIENT_SECRET=$CLIENT_SECRET|g" .env
fi

echo ""
echo "✅ App Registration completed!"
echo "📋 Information:"
echo "   Application (client) ID: $APP_ID"
echo "   Display Name: $APP_DISPLAY_NAME"
echo "   Redirect URI: $REDIRECT_URI"
echo ""
echo "🔒 IMPORTANT: Credentials have been saved to .env"
echo "   Do not share this file. It's already in .gitignore"
echo ""
echo "📋 Next step:"
echo "   Run: ./configure-auth.sh"
echo ""
