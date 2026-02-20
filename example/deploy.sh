#!/bin/bash

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
else
    echo "❌ Error: .env file not found"
    exit 1
fi

echo "🚀 Starting deployment to Azure..."

# 1. Verify that Resource Group exists, if not create it
echo "📦 Verifying Resource Group..."
if ! az group show --name $RESOURCE_GROUP &> /dev/null; then
    echo "Creating Resource Group..."
    az group create \
        --name $RESOURCE_GROUP \
        --location $LOCATION
else
    echo "Resource Group already exists ✓"
fi

# 2. Verify that Container Registry exists, if not create it
echo "🐳 Verifying Container Registry..."
if ! az acr show --name $ACR_NAME &> /dev/null; then
    echo "Creating Container Registry..."
    az acr create \
        --resource-group $RESOURCE_GROUP \
        --name $ACR_NAME \
        --sku Basic \
        --admin-enabled true
else
    echo "Container Registry already exists ✓"
fi

# 3. Build and Push image
echo "🔨 Building and pushing image..."
az acr build \
    --registry $ACR_NAME \
    --image $IMAGE_NAME:$IMAGE_TAG \
    .

# 4. Verify that Container App Environment exists, if not create it
echo "🌐 Verifying Container App Environment..."
if ! az containerapp env show --name $CONTAINER_ENV_NAME --resource-group $RESOURCE_GROUP &> /dev/null; then
    echo "Creating Container App Environment..."
    az containerapp env create \
        --name $CONTAINER_ENV_NAME \
        --resource-group $RESOURCE_GROUP \
        --location $LOCATION
else
    echo "Container App Environment already exists ✓"
fi

# 5. Get ACR credentials
ACR_USERNAME=$(az acr credential show --name $ACR_NAME --query username -o tsv)
ACR_PASSWORD=$(az acr credential show --name $ACR_NAME --query passwords[0].value -o tsv)

# 6. Verify if Container App exists
if az containerapp show --name $CONTAINER_APP_NAME --resource-group $RESOURCE_GROUP &> /dev/null; then
    echo "📱 Updating existing Container App..."
    az containerapp update \
        --name $CONTAINER_APP_NAME \
        --resource-group $RESOURCE_GROUP \
        --image $ACR_NAME.azurecr.io/$IMAGE_NAME:$IMAGE_TAG
else
    echo "📱 Creating Container App..."
    az containerapp create \
        --name $CONTAINER_APP_NAME \
        --resource-group $RESOURCE_GROUP \
        --environment $CONTAINER_ENV_NAME \
        --image $ACR_NAME.azurecr.io/$IMAGE_NAME:$IMAGE_TAG \
        --target-port $TARGET_PORT \
        --ingress external \
        --registry-server $ACR_NAME.azurecr.io \
        --registry-username $ACR_USERNAME \
        --registry-password $ACR_PASSWORD \
        --cpu 0.25 \
        --memory 0.5Gi
fi

# 7. Get application URL
APP_URL=$(az containerapp show \
    --name $CONTAINER_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --query properties.configuration.ingress.fqdn -o tsv)

echo ""
echo "✅ Deployment completed!"
echo "🌐 Application URL: https://$APP_URL"
echo ""
echo "📋 Next steps to enable Entra ID:"
echo "1. Run: ./register-entra-app.sh"
echo "   (This will automatically create the App Registration in Entra ID)"
echo "2. Run: ./configure-auth.sh"
echo "   (This will configure authentication in the Container App)"
echo ""
echo "💾 Saving URL to .env..."

# Actualizar .env con la URL
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    sed -i '' "s|APP_URL=.*|APP_URL=https://$APP_URL|g" .env
    sed -i '' "s|REDIRECT_URI=.*|REDIRECT_URI=https://$APP_URL/.auth/login/aad/callback|g" .env
else
    # Linux
    sed -i "s|APP_URL=.*|APP_URL=https://$APP_URL|g" .env
    sed -i "s|REDIRECT_URI=.*|REDIRECT_URI=https://$APP_URL/.auth/login/aad/callback|g" .env
fi

echo "✅ Configuración guardada en .env"
