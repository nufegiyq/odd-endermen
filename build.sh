#!/bin/bash
# Builds the odd endermen: the plugin, the Geyser extension and both packs. Needs Python 3 and Java 25 or newer (javac and jar).
# Usage: bash build.sh /path/to/your/paper-server
# That server must have been started once with Geyser installed, so its libraries are there to build against.
set -e
S=$(cd "${1:?the folder of your Paper server}" && pwd); cd "$(dirname "$0")"
G=$(ls "$S"/plugins/Geyser-*.jar | head -1); CP="$(find -L "$S/libraries" "$S/versions" -name '*.jar' | tr '\n' ':')$G"
B=${JAVA_HOME:+$JAVA_HOME/bin/}; "${B}javac" -version > /dev/null 2>&1 || { echo "Java not found. Set JAVA_HOME to a Java 25 or newer."; exit 1; }
rm -rf plug/out ext/out; mkdir -p plug/out ext/out
python3 export.py        # writes both packs, and the Java side of the movement
"${B}javac" -nowarn -d plug/out -cp "$CP" plug/src/enders/*.java
cp plug/plugin.yml plug/config.yml rig.txt blocks.txt oddenders-java.zip plug/out/
"${B}jar" cf OddEndermen.jar -C plug/out .
"${B}javac" -nowarn -d ext/out -cp "$CP" ext/src/enders/*.java
cp ext/extension.yml ext/out/
"${B}jar" cf OddEndermenBedrock.jar -C ext/out .
echo "Done: OddEndermen.jar, OddEndermenBedrock.jar, oddenders.mcpack, oddenders-java.zip"
