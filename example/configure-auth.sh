#!/bin/bash

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
else
    echo "❌ Error: .env file not found"
    exit 1
fi

echo "🔐 Configuring Entra ID authentication..."

# Verify that Entra ID variables are configured
if [ -z "$ENTRA_CLIENT_ID" ]; then
    echo "❌ Error: ENTRA_CLIENT_ID not configured in .env"
    echo "Please run first: ./register-entra-app.sh"
    exit 1
fi

if [ -z "$ENTRA_CLIENT_SECRET" ]; then
    echo "❌ Error: ENTRA_CLIENT_SECRET not configured in .env"
    echo "Please run first: ./register-entra-app.sh"
    exit 1
fi

# Configure authentication in Container App
echo "⚙️ Enabling Microsoft Entra ID authentication..."

# First, create the secret in the Container App
echo "🔑 Configuring Client Secret..."
az containerapp secret set \
    --name $CONTAINER_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --secrets microsoft-provider-authentication-secret=$ENTRA_CLIENT_SECRET

# Then, configure the authentication provider
echo "🔐 Configuring authentication provider..."
az containerapp auth microsoft update \
    --name $CONTAINER_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --client-id $ENTRA_CLIENT_ID \
    --client-secret-name microsoft-provider-authentication-secret \
    --issuer https://login.microsoftonline.com/$AZURE_TENANT_ID/v2.0 \
    --yes

# Configure required authentication policy
echo "🔒 Configuring authentication policy..."
az containerapp auth update \
    --name $CONTAINER_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --redirect-provider azureactivedirectory \
    --unauthenticated-client-action RedirectToLoginPage

echo ""
echo "✅ Entra ID authentication configured successfully!"
echo "🌐 Application URL: $APP_URL"
echo "🔐 Users must authenticate with Entra ID to access"
echo ""
echo "🧪 Test the application:"
echo "   1. Visit: $APP_URL"
echo "   2. You will be redirected to Microsoft login"
echo "   3. After authentication, you will see your user information"
echo ""
echo "📋 Useful commands:"
echo "   - View logs: az containerapp logs show --name $CONTAINER_APP_NAME --resource-group $RESOURCE_GROUP --tail 50"
echo "   - View status: az containerapp show --name $CONTAINER_APP_NAME --resource-group $RESOURCE_GROUP"
echo ""
