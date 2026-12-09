# Qled Operational Playbook

## Verified Operational Commands

### 1. Build, Bundle Assembly & LaunchServices Registration
- **Working Directory**: `/Users/kael/Projects/Qled`
- **Full Pipeline Command**:
  ```bash
  swift build -c release && cp .build/release/Qled dist/Qled.app/Contents/MacOS/Qled && cp Info.plist dist/Qled.app/Contents/Info.plist && cp Sources/Qled/Resources/index.html dist/Qled.app/Contents/Resources/index.html && codesign --force --deep --sign - dist/Qled.app && /System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f dist/Qled.app
  ```
- **Description**: Build release binary, assemble `dist/Qled.app` bundle, ad-hoc sign, and register `qled://` URL scheme with macOS LaunchServices.
