#!/bin/bash
set -e
SPEC_DIR="$(dirname "$0")/specs"
mkdir -p "$SPEC_DIR"

# Portainer CE API (Swagger 2.0 from SwaggerHub)
curl -sL "https://app.swaggerhub.com/apiproxy/registry/portainer/portainer-ce/2.21.5" -o "$SPEC_DIR/portainer.json"

# Alternates if the above stops working:
# - Export from a running Portainer instance: GET /api/swagger.json
# - https://app.swaggerhub.com/apis/portainer/portainer-ce (browse versions)

echo "Portainer spec downloaded to $SPEC_DIR/portainer.json"
