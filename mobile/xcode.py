"""Prepare a self-contained SBW Xcode project from the same sources as the IPA."""
import json, plistlib, shutil, subprocess, sys
from pathlib import Path

root=Path(__file__).resolve().parents[1]
out=root/'dist-local'/'iPhone'
out.mkdir(parents=True, exist_ok=True)
def run(*args):
    subprocess.run([sys.executable,*args], check=True,cwd=root)
run('build.py')
run('mobile/bundle.py',str(out/'library'))
shutil.copyfile(root/'mobile/Player.swift',out/'Player.swift')
(out/'Info.plist').write_bytes(plistlib.dumps(dict(
    CFBundleIdentifier='$(PRODUCT_BUNDLE_IDENTIFIER)', CFBundleName='SBW',
    CFBundleExecutable='$(EXECUTABLE_NAME)', CFBundleDisplayName='SBW Player',
    CFBundlePackageType='APPL', CFBundleVersion='1', CFBundleShortVersionString='1.0',
    LSRequiresIPhoneOS=True, UILaunchScreen={}, UIBackgroundModes=['audio'],
    CFBundleIcons={'CFBundlePrimaryIcon':{'CFBundleIconFiles':['Icon']}})))
files=[('Player.swift','sourcecode.swift'),('library','folder')]
for n in [2,3]:
    name=f'Icon@{n}x.png'
    if shutil.which('sips'):
        subprocess.run(['sips','-z',str(60*n),str(60*n),str(root/'assets/player-512.png'),'--out',str(out/name)],check=True)
    else:
        subprocess.run(['convert',str(root/'assets/player-512.png'),'-resize',str(60*n)+'x',str(out/name)],check=True)
    files.append((name,'image.png'))

objects={}
def add(isa, **kwargs):
    key=f'ABCD{len(objects)+1:020X}'
    objects[key]=dict(isa=isa,**kwargs)
    return key
def configurations(settings):
    ids=[add('XCBuildConfiguration',name=n,buildSettings=settings) for n in ['Debug','Release']]
    return add('XCConfigurationList',buildConfigurations=ids,defaultConfigurationIsVisible='0',defaultConfigurationName='Release')
refs=[add('PBXFileReference',path=p,lastKnownFileType=t,sourceTree='<group>') for p,t in files]
build=[add('PBXBuildFile',fileRef=r) for r in refs]
product=add('PBXFileReference',path='SBW.app',explicitFileType='wrapper.application',sourceTree='BUILT_PRODUCTS_DIR',includeInIndex='0')
group=add('PBXGroup',children=[product],name='Products',sourceTree='<group>')
main=add('PBXGroup',children=refs+[group],sourceTree='<group>')
phases=[add('PBX'+name+'BuildPhase',files=items,buildActionMask='2147483647',runOnlyForDeploymentPostprocessing='0')
        for name,items in [('Sources',build[:1]),('Frameworks',[]),('Resources',build[1:])]]
config=configurations(dict(CODE_SIGN_STYLE='Automatic',INFOPLIST_FILE='Info.plist',
      PRODUCT_BUNDLE_IDENTIFIER='app.synthbeatswaves.player',PRODUCT_NAME='SBW',
      SWIFT_VERSION='5.0',TARGETED_DEVICE_FAMILY='1',SUPPORTED_PLATFORMS='iphoneos iphonesimulator'))
target=add('PBXNativeTarget',buildConfigurationList=config,buildPhases=phases,buildRules=[],dependencies=[],
           name='SBW',productName='SBW',productReference=product,productType='com.apple.product-type.application')
project=add('PBXProject',buildConfigurationList=configurations(dict(SDKROOT='iphoneos',IPHONEOS_DEPLOYMENT_TARGET='16.0',CLANG_ENABLE_MODULES='YES')),
            compatibilityVersion='Xcode 14.0',developmentRegion='en',knownRegions=['en','Base'],mainGroup=main,productRefGroup=group,
            projectDirPath='',projectRoot='',targets=[target])
package=out/'SBW.xcodeproj'
package.mkdir(exist_ok=True)
(package/'project.pbxproj').write_bytes(plistlib.dumps(dict(archiveVersion='1',classes={},objectVersion='56',objects=objects,rootObject=project)))
print('Open',package)
