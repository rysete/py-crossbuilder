#!/bin/bash
# Monitor do build do Canivete Voador para Windows

echo "🔍 Monitorando build do Docker..."
echo ""

while true; do
    if pgrep -f "podman build" > /dev/null; then
        echo -n "$(date '+%H:%M:%S') - Build em andamento... "
        tail -1 /tmp/docker-build.log 2>/dev/null | head -c 80
        echo ""
        sleep 5
    else
        echo ""
        echo "✅ Build finalizado!"
        echo ""
        echo "📋 Últimas linhas do log:"
        tail -20 /tmp/docker-build.log
        break
    fi
done

