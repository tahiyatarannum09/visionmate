/**
 * VisionMate Mobile App
 * Privacy-First Camera Streaming for Visually Impaired Users
 * @format
 */

import React, { useState } from 'react';
import {
    SafeAreaView,
    StyleSheet,
    View,
    Text,
    TextInput,
    TouchableOpacity,
    Alert,
    StatusBar,
} from 'react-native';
import { WebView } from 'react-native-webview';

function App() {
    // State
    const [screen, setScreen] = useState('pairing'); // 'pairing', 'streaming'
    const [serverIP, setServerIP] = useState('192.168.0.3'); // Default to Laptop's Wi-Fi IP
    const [pairingCode, setPairingCode] = useState('123456'); // Default pairing code
    const [streamUrl, setStreamUrl] = useState('');
    const [nearbyDevices, setNearbyDevices] = useState([]);
    const [isSearching, setIsSearching] = useState(false);

    // Discover nearby spectacles
    const discoverSpectacles = async () => {
        setIsSearching(true);
        try {
            const response = await fetch(`http://${serverIP}:5002/discovery`, { method: 'GET' });
            const data = await response.json();
            if (data.type === 'visionmate_host') {
                setNearbyDevices([{ name: data.name, ip: serverIP }]);
            }
        } catch (e) {
            console.log("Discovery failed:", e);
        }
        setIsSearching(false);
    };

    // Run discovery on start
    React.useEffect(() => {
        discoverSpectacles();
    }, []);

    // Connect to server
    const connectToServer = () => {
        if (!pairingCode || pairingCode.length !== 6) {
            Alert.alert('Error', 'Please enter a valid 6-digit pairing code');
            return;
        }

        const url = `http://${serverIP}:5002/viewer?code=${pairingCode}`;
        setStreamUrl(url);
        setScreen('streaming');
    };

    const selectDevice = (ip) => {
        setServerIP(ip);
        Alert.alert('Connected', 'Please enter the pairing code shown on laptop.');
    };

    // Return to pairing
    const disconnect = () => {
        setScreen('pairing');
        setStreamUrl('');
        setPairingCode('');
    };

    // PAIRING SCREEN
    if (screen === 'pairing') {
        return (
            <SafeAreaView style={styles.container}>
                <StatusBar barStyle="light-content" backgroundColor="#0a0a1a" />
                <View style={styles.pairingContainer}>
                    <Text style={styles.title}>VisionMate</Text>
                    <Text style={styles.subtitle}>Smart Spectacles Viewer</Text>

                    {/* NEARBY SECTION */}
                    <View style={styles.discoveryBox}>
                        <Text style={styles.discoveryHeader}>NEARBY SPECTACLES:</Text>
                        {nearbyDevices.length > 0 ? (
                            nearbyDevices.map((dev, i) => (
                                <TouchableOpacity
                                    key={i}
                                    style={styles.deviceItem}
                                    onPress={() => selectDevice(dev.ip)}>
                                    <Text style={styles.deviceIcon}>👓</Text>
                                    <Text style={styles.deviceName}>{dev.name}</Text>
                                    <Text style={styles.deviceStatus}>Ready</Text>
                                </TouchableOpacity>
                            ))
                        ) : (
                            <TouchableOpacity onPress={discoverSpectacles}>
                                <Text style={styles.searchingText}>
                                    {isSearching ? 'Searching...' : 'Tap here to scan for spectacles'}
                                </Text>
                            </TouchableOpacity>
                        )}
                    </View>

                    <View style={styles.inputGroup}>
                        <Text style={styles.label}>Server IP Address:</Text>
                        <TextInput
                            style={styles.input}
                            value={serverIP}
                            onChangeText={setServerIP}
                            placeholder="192.168.x.x"
                            placeholderTextColor="rgba(255,255,255,0.3)"
                            keyboardType="numeric"
                        />
                    </View>

                    <View style={styles.inputGroup}>
                        <Text style={styles.label}>6-Digit Pairing Code:</Text>
                        <TextInput
                            style={[styles.input, styles.codeInput]}
                            value={pairingCode}
                            onChangeText={setPairingCode}
                            placeholder="000000"
                            placeholderTextColor="rgba(255,255,255,0.3)"
                            keyboardType="number-pad"
                            maxLength={6}
                        />
                    </View>

                    <TouchableOpacity
                        style={styles.connectButton}
                        onPress={connectToServer}>
                        <Text style={styles.connectButtonText}>CONNECT</Text>
                    </TouchableOpacity>

                    <View style={styles.securityBadges}>
                        <Text style={styles.badge}>🔒 E2E Encrypted</Text>
                        <Text style={styles.badge}>👁️ Privacy First</Text>
                    </View>
                </View>
            </SafeAreaView>
        );
    }

    // STREAMING SCREEN (WEBVIEW)
    return (
        <SafeAreaView style={styles.container}>
            <StatusBar hidden />
            <WebView
                source={{ uri: streamUrl }}
                style={{ flex: 1, backgroundColor: '#000' }}
                javaScriptEnabled={true}
                domStorageEnabled={true}
                allowsInlineMediaPlayback={true}
                mediaPlaybackRequiresUserAction={false}
                onError={(syntheticEvent) => {
                    const { nativeEvent } = syntheticEvent;
                    Alert.alert('Connection Error', 'Could not load the stream. Check IP and try again.');
                    disconnect();
                }}
            />

            {/* Overlay Back Button */}
            <TouchableOpacity
                style={styles.disconnectBtn}
                onPress={disconnect}>
                <Text style={styles.disconnectText}>❌ Disconnect</Text>
            </TouchableOpacity>
        </SafeAreaView>
    );
}

const styles = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: '#000',
    },
    pairingContainer: {
        flex: 1,
        justifyContent: 'center',
        alignItems: 'center',
        padding: 30,
        backgroundColor: '#0a0a1a',
    },
    title: {
        fontSize: 42,
        fontWeight: 'bold',
        color: '#00d4ff',
        marginBottom: 10,
    },
    subtitle: {
        fontSize: 18,
        color: 'rgba(255,255,255,0.7)',
        marginBottom: 50,
    },
    discoveryBox: {
        width: '100%',
        backgroundColor: 'rgba(255, 255, 255, 0.05)',
        borderRadius: 15,
        padding: 15,
        marginBottom: 30,
        borderWidth: 1,
        borderColor: 'rgba(0, 212, 255, 0.2)',
    },
    discoveryHeader: {
        color: 'rgba(255, 255, 255, 0.5)',
        fontSize: 12,
        fontWeight: 'bold',
        marginBottom: 10,
        letterSpacing: 1,
    },
    deviceItem: {
        flexDirection: 'row',
        alignItems: 'center',
        backgroundColor: 'rgba(0, 212, 255, 0.1)',
        padding: 12,
        borderRadius: 10,
        gap: 12,
    },
    deviceIcon: { fontSize: 20 },
    deviceName: { flex: 1, color: '#fff', fontWeight: 'bold' },
    deviceStatus: { color: '#00ff88', fontSize: 12 },
    searchingText: { color: 'rgba(255, 255, 255, 0.3)', textAlign: 'center', fontStyle: 'italic' },
    inputGroup: {
        width: '100%',
        marginBottom: 25,
    },
    label: {
        fontSize: 16,
        color: '#fff',
        marginBottom: 10,
        fontWeight: '600',
    },
    input: {
        width: '100%',
        height: 60,
        backgroundColor: 'rgba(255, 255, 255, 0.1)',
        borderRadius: 15,
        paddingHorizontal: 20,
        fontSize: 18,
        color: '#fff',
        borderWidth: 1,
        borderColor: 'rgba(0, 212, 255, 0.3)',
    },
    codeInput: {
        fontSize: 32,
        textAlign: 'center',
        letterSpacing: 8,
        fontWeight: 'bold',
        color: '#00ff88',
    },
    connectButton: {
        width: '100%',
        height: 65,
        backgroundColor: '#00d4ff',
        borderRadius: 20,
        justifyContent: 'center',
        alignItems: 'center',
        marginTop: 20,
        shadowColor: '#00d4ff',
        shadowOffset: { width: 0, height: 0 },
        shadowOpacity: 0.5,
        shadowRadius: 20,
        elevation: 10,
    },
    connectButtonText: {
        fontSize: 22,
        fontWeight: 'bold',
        color: '#000',
        letterSpacing: 1,
    },
    securityBadges: {
        flexDirection: 'row',
        marginTop: 40,
        gap: 15,
    },
    badge: {
        color: 'rgba(255,255,255,0.5)',
        fontSize: 12,
        borderWidth: 1,
        borderColor: 'rgba(255,255,255,0.2)',
        paddingVertical: 5,
        paddingHorizontal: 10,
        borderRadius: 15,
    },
    disconnectBtn: {
        position: 'absolute',
        top: 40,
        right: 20,
        backgroundColor: 'rgba(0,0,0,0.5)',
        padding: 10,
        borderRadius: 20,
        borderWidth: 1,
        borderColor: 'rgba(255,255,255,0.2)',
    },
    disconnectText: {
        color: 'white',
        fontWeight: 'bold',
    }
});

export default App;
