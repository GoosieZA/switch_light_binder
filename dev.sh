#!/bin/bash

echo "Switch Light Binder Development Helper"
echo "======================================"

show_help() {
    echo "Usage: $0 [command]"
    echo ""
    echo "Commands:"
    echo "  test       - Run the integration test script"
    echo "  install    - Copy integration to Home Assistant custom_components"
    echo "  validate   - Check integration structure"
    echo "  hacs       - Check HACS compatibility"
    echo "  clean      - Remove __pycache__ files"
    echo "  help       - Show this help message"
    echo ""
}

run_test() {
    echo "Running integration test..."
    python3 test_integration.py
}

validate_structure() {
    echo "Validating integration structure..."
    
    required_files=(
        "custom_components/switch_light_binder/manifest.json"
        "custom_components/switch_light_binder/__init__.py"
        "custom_components/switch_light_binder/const.py"
        "custom_components/switch_light_binder/coordinator.py"
        "custom_components/switch_light_binder/config_flow.py"
        "custom_components/switch_light_binder/services.yaml"
        "custom_components/switch_light_binder/translations/en.json"
        "hacs.json"
        "LICENSE"
        "info.md"
    )
    
    all_good=true
    for file in "${required_files[@]}"; do
        if [[ -f "$file" ]]; then
            echo "✓ $file"
        else
            echo "✗ $file (missing)"
            all_good=false
        fi
    done
    
    if $all_good; then
        echo ""
        echo "✓ All required files present!"
    else
        echo ""
        echo "✗ Some required files are missing"
    fi
}

check_hacs() {
    echo "Checking HACS compatibility..."
    
    if [[ ! -f "hacs.json" ]]; then
        echo "✗ hacs.json missing"
        return 1
    fi
    
    if [[ ! -f "info.md" ]]; then
        echo "✗ info.md missing"
        return 1
    fi
    
    if [[ ! -f "LICENSE" ]]; then
        echo "✗ LICENSE missing"
        return 1
    fi
    
    echo "✓ hacs.json present"
    echo "✓ info.md present"
    echo "✓ LICENSE present"
    echo "✓ HACS compatible structure detected"
}

install_to_ha() {
    if [[ -z "$1" ]]; then
        echo "Usage: $0 install <path_to_home_assistant_config>"
        echo "Example: $0 install /home/homeassistant/.homeassistant"
        return 1
    fi
    
    ha_config_path="$1"
    target_path="$ha_config_path/custom_components/switch_light_binder"
    
    if [[ ! -d "$ha_config_path" ]]; then
        echo "Error: Home Assistant config directory not found: $ha_config_path"
        return 1
    fi
    
    echo "Installing to: $target_path"
    
    mkdir -p "$ha_config_path/custom_components"
    
    cp -r "custom_components/switch_light_binder" "$target_path"
    
    echo "✓ Integration installed successfully!"
    echo "Please restart Home Assistant to load the integration."
}

clean_cache() {
    echo "Cleaning cache files..."
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    find . -name "*.pyc" -delete 2>/dev/null || true
    echo "✓ Cache files cleaned"
}

case "${1:-help}" in
    test)
        run_test
        ;;
    install)
        install_to_ha "$2"
        ;;
    validate)
        validate_structure
        ;;
    hacs)
        check_hacs
        ;;
    clean)
        clean_cache
        ;;
    help|*)
        show_help
        ;;
esac
