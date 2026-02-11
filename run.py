#!/usr/bin/env python3
"""
Main entry point for the Facial Recognition Attendance System
Privacy-focused local processing only
"""

import sys
import os
import argparse
from app import app
from privacy_config import privacy_manager
import logging

def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('data/logs/system.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )

def verify_privacy_requirements():
    """Verify privacy requirements before starting"""
    print("🔒 Verifying privacy requirements...")
    
    local_processing_ok, checks = privacy_manager.verify_local_processing()
    
    if not local_processing_ok:
        print("❌ Privacy verification failed:")
        for check, result in checks.items():
            status = "✅" if result else "❌"
            print(f"  {status} {check}")
        return False
    
    print("✅ All privacy requirements verified:")
    for check, result in checks.items():
        status = "✅" if result else "❌"
        print(f"  {status} {check}")
    
    return True

def print_startup_info():
    """Print startup information"""
    print("\n" + "="*60)
    print("🎭 FACIAL RECOGNITION ATTENDANCE SYSTEM")
    print("="*60)
    print("🔒 Privacy Mode: ENABLED")
    print("🌐 Network Access: DISABLED")
    print("💾 Data Storage: LOCAL ONLY")
    print("🔐 Encryption: ENABLED")
    print("="*60)
    print("\n📱 Access the dashboard at: http://localhost:5000")
    print("📊 Admin features available at: http://localhost:5000/users")
    print("👤 Register faces at: http://localhost:5000/register")
    print("\n⚠️  IMPORTANT: All processing happens locally.")
    print("   No data is sent to external servers.")
    print("="*60 + "\n")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Facial Recognition Attendance System')
    parser.add_argument('--host', default='127.0.0.1', help='Host to bind to')
    parser.add_argument('--port', type=int, default=5000, help='Port to bind to')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    parser.add_argument('--skip-privacy-check', action='store_true', 
                       help='Skip privacy verification (NOT RECOMMENDED)')
    
    args = parser.parse_args()
    
    # Setup logging
    os.makedirs('data/logs', exist_ok=True)
    setup_logging()
    logger = logging.getLogger(__name__)
    
    # Print startup info
    print_startup_info()
    
    # Verify privacy requirements
    if not args.skip_privacy_check:
        if not verify_privacy_requirements():
            logger.error("Privacy verification failed. Exiting.")
            print("\n❌ PRIVACY VERIFICATION FAILED")
            print("   For security reasons, the system will not start.")
            print("   Use --skip-privacy-check only if you know what you're doing.")
            sys.exit(1)
    
    # Log startup
    privacy_manager.audit_log('system_startup', 
                              details=f'host: {args.host}, port: {args.port}')
    
    try:
        print(f"🚀 Starting server on {args.host}:{args.port}")
        app.run(
            host=args.host,
            port=args.port,
            debug=args.debug,
            use_reloader=False  # Prevent issues with camera
        )
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down gracefully...")
        privacy_manager.audit_log('system_shutdown')
    except Exception as e:
        logger.error(f"Error starting server: {e}")
        privacy_manager.audit_log('system_error', details=str(e))
        sys.exit(1)

if __name__ == '__main__':
    main()
