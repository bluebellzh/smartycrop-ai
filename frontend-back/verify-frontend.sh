#!/bin/bash

echo "Verifying Frontend Setup..."
echo "=========================="

# Check if node_modules exist
if [ -d "node_modules" ]; then
    echo "✅ node_modules found"
else
    echo "❌ node_modules not found - run npm install"
    exit 1
fi

# Check if required dependencies are installed
echo ""
echo "Checking dependencies..."
npm list @radix-ui/react-tabs @radix-ui/react-progress axios react-hot-toast 2>/dev/null | grep -E "@radix-ui/react-tabs|@radix-ui/react-progress|axios|react-hot-toast"

# Check if UI components exist
echo ""
echo "Checking UI components..."
for file in Button Card Input Label Badge Progress Tabs; do
    if [ -f "src/components/ui/${file}.tsx" ]; then
        echo "✅ ${file}.tsx exists"
    else
        echo "❌ ${file}.tsx missing"
    fi
done

# Check if auth components exist
echo ""
echo "Checking auth components..."
if [ -f "src/components/LoginPage.tsx" ]; then
    echo "✅ LoginPage.tsx exists"
else
    echo "❌ LoginPage.tsx missing"
fi

if [ -f "src/components/UserDashboard.tsx" ]; then
    echo "✅ UserDashboard.tsx exists"
else
    echo "❌ UserDashboard.tsx missing"
fi

if [ -f "src/hooks/useAuth.tsx" ]; then
    echo "✅ useAuth.tsx exists"
else
    echo "❌ useAuth.tsx missing"
fi

# Check if API is running
echo ""
echo "Checking API..."
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ API is running"
else
    echo "❌ API is not running"
fi

# Check if frontend is running
echo ""
echo "Checking frontend..."
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo "✅ Frontend is running"
else
    echo "❌ Frontend is not running"
fi

echo ""
echo "Setup verification complete!"