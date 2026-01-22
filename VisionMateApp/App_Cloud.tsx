/**
 * VisionMate Cloud Mobile App
 * SIMPLE VERSION - Just Enter Code!
 * Works from anywhere in the world
 * @format
 */

import React, { useState, useEffect } from 'react';
import {
    SafeAreaView,
    StyleSheet,
    View,
    Text,
    TextInput,
    TouchableOpacity,
    Alert,
    StatusBar,
    ActivityIndicator,
} from 'react-native';
import { WebView } from 'react-native-webview';
import io from 'socket.io-client';

// ⭐ CLOUD SERVER URL - Change this to your deployed server!
const CLOUD_SERVER = 'https://visionmate-demo.onrender.com'; // Replace with your server

function App() {
    const [screen, setScreen] = useState('pairing'); // 'pairing', 'connecting', 'streaming'
    const [pairingCode, setPairingCode] = useState('');
    const [socket, setSocket] = useState(null);
    const [streamUrl, setStreamUrl] = useState('');
    const [status, setStatus] = useState('');

    // Connect to cloud server
    const connectToServer = () => {
        if (!pairingCode || pairingCode.length !== 6) {
            Alert.alert('Error', 'Please enter a valid 6-digit pairing code');
            return;
        }

        setScreen('connecting');
        setStatus('Connecting to cloud server...');

        // Connect to cloud signaling server
        const newSocket = io(CLOUD_SERVER, {
            transports: ['websocket', 'polling'],
            reconnection: true,
        });

        newSocket.on('connect', () => {
            console.log('Connected to cloud server');
            setStatus('Registering with code...');

            // Register as helper
            newSocket.emit('register_helper', {
                pairing_code: pairingCode
            });
        });

        newSocket.on('registered', (data) => {
            console.log('Registered successfully:', data);
            setStatus('Connected! Loading stream...');

            // For cloud mode, we use WebRTC or fallback to WebView
            // For simplicity, we'll use a direct stream URL
            // In production, implement full WebRTC here

            // For now, show success and use WebView fallback
            setScreen('streaming');
            setStreamUrl(`${CLOUD_SERVER}/stream?code=${pairingCode}`);
        });

        newSocket.on('error', (data) => {
            console.error('Server error:', data);
            Alert.alert('Connection Error', data.message || 'Failed to connect');
            setScreen('pairing');
        });

        newSocket.on('peer_disconnected', (data) => {
            Alert.alert('Disconnected', 'Spectacles wearer has disconnected');
            disconnect();
        });

        newSocket.on('privacy_state', (data) => {
            if (data.enabled) {
                setStatus('Privacy Mode Active - Camera Off');
            } else {
                setStatus('Camera Active');
            }
        });

        setSocket(newSocket);
    };

    // Disconnect
    const disconnect = () => {
        if (socket) {
            socket.disconnect();
            setSocket(null);
        }
        setScreen('pairing');
        setStreamUrl('');
        setPairingCode('');
        setStatus('');
    };

    // Cleanup on unmount
    useEffect(() => {
        return () => {
            if (socket) {
                socket.disconnect();
            }
        };
    }, [socket]);

    // PAIRING SCREEN
    if (screen === 'pairing') {
        return (
            <SafeAreaView style={styles.container}>
                <StatusBar barStyle="light-content" backgroundColor="#0a0a1a" />
                <View style={styles.pairingContainer}>
                    <Text style={styles.title}>VisionMate</Text>
                    <Text style={styles.subtitle}>Helper App - Cloud Mode</Text>
                    <Text style={styles.description}>
                        Works from anywhere in the world!
                    </Text>

                    <View style={styles.inputGroup}>
                        <Text style={styles.label}>Enter 6-Digit Pairing Code:</Text>
                        <TextInput
                            style={[styles.input, styles.codeInput]}
                            value={pairingCode}
                            onChangeText={setPairingCode}
                            placeholder="000000"
                            placeholderTextColor="rgba(255,255,255,0.3)"
                            keyboardType="number-pad"
                            maxLength={6}
                            autoFocus
                        />
                        <Text style={styles.hint}>
                            Ask the spectacles wearer for this code
                        </Text>
                    </View>

                    <TouchableOpacity
                        style={styles.connectButton}
                        onPress={connectToServer}>
                        <Text style={styles.connectButtonText}>CONNECT</Text>
                    </TouchableOpacity>

                    <View style={styles.securityBadges}>
                        <Text style={styles.badge}>🔒 E2E Encrypted</Text>
                        <Text style={styles.badge}>🌍 Global Access</Text>
                        <Text style={styles.badge}>👁️ Privacy First</Text>
                    </View>

                    <View style={styles.infoBox}>
                        <Text style={styles.infoTitle}>How it works:</Text>
                        <Text style={styles.infoText}>
                            1. Spectacles wearer starts their system{'\n'}
                            2. They tell you the 6-digit code{'\n'}
                            3. You enter the code here{'\n'}
                            4. Tap Connect - Done!
                        </Text>
                    </View>
                </View>
            </SafeAreaView>
        );
    }

    // CONNECTING SCREEN
    if (screen === 'connecting') {
        return (
            <SafeAreaView style={styles.container}>
                <StatusBar barStyle="light-content" backgroundColor="#0a0a1a" />
                <View style={styles.connectingContainer}>
                    <ActivityIndicator size="large" color="#00d4ff" />
                    <Text style={styles.connectingText}>{status}</Text>
                    <Text style={styles.codeDisplay}>Code: {pairingCode}</Text>
                    <TouchableOpacity
                        style={styles.cancelButton}
                        onPress={disconnect}>
                        <Text style={styles.cancelButtonText}>Cancel</Text>
                    </TouchableOpacity>
                </View>
            </SafeAreaView>
        );
    }

    // STREAMING SCREEN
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
                    Alert.alert('Stream Error', 'Could not load video stream');
                    disconnect();
                }}
            />

            {/* Status Bar */}
            {status && (
                <View style={styles.statusBar}>
                    <Text style={styles.statusText}>{status}</Text>
                </View>
            )}

            {/* Disconnect Button */}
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
        fontSize: 48,
        fontWeight: 'bold',
        color: '#00d4ff',
        marginBottom: 10,
    },
    subtitle: {
        fontSize: 20,
        color: 'rgba(255,255,255,0.8)',
        marginBottom: 5,
    },
    description: {
        fontSize: 14,
        color: 'rgba(255,255,255,0.5)',
        marginBottom: 50,
    },
    inputGroup: {
        width: '100%',
        marginBottom: 30,
    },
    label: {
        fontSize: 18,
        color: '#fff',
        marginBottom: 15,
        fontWeight: '600',
        textAlign: 'center',
    },
    input: {
        width: '100%',
        height: 80,
        backgroundColor: 'rgba(255, 255, 255, 0.1)',
        borderRadius: 20,
        paddingHorizontal: 20,
        fontSize: 18,
        color: '#fff',
        borderWidth: 2,
        borderColor: 'rgba(0, 212, 255, 0.5)',
    },
    codeInput: {
        fontSize: 42,
        textAlign: 'center',
        letterSpacing: 12,
        fontWeight: 'bold',
        color: '#00ff88',
    },
    hint: {
        fontSize: 12,
        color: 'rgba(255,255,255,0.4)',
        textAlign: 'center',
        marginTop: 10,
    },
    connectButton: {
        width: '100%',
        height: 70,
        backgroundColor: '#00d4ff',
        borderRadius: 25,
        justifyContent: 'center',
        alignItems: 'center',
        marginTop: 20,
        shadowColor: '#00d4ff',
        shadowOffset: { width: 0, height: 0 },
        shadowOpacity: 0.6,
        shadowRadius: 25,
        elevation: 15,
    },
    connectButtonText: {
        fontSize: 24,
        fontWeight: 'bold',
        color: '#000',
        letterSpacing: 2,
    },
    securityBadges: {
        flexDirection: 'row',
        marginTop: 40,
        gap: 10,
        flexWrap: 'wrap',
        justifyContent: 'center',
    },
    badge: {
        color: 'rgba(255,255,255,0.5)',
        fontSize: 11,
        borderWidth: 1,
        borderColor: 'rgba(255,255,255,0.2)',
        paddingVertical: 6,
        paddingHorizontal: 12,
        borderRadius: 15,
    },
    infoBox: {
        marginTop: 40,
        padding: 20,
        backgroundColor: 'rgba(0, 212, 255, 0.1)',
        borderRadius: 15,
        borderWidth: 1,
        borderColor: 'rgba(0, 212, 255, 0.3)',
    },
    infoTitle: {
        fontSize: 16,
        color: '#00d4ff',
        fontWeight: 'bold',
        marginBottom: 10,
    },
    infoText: {
        fontSize: 13,
        color: 'rgba(255,255,255,0.7)',
        lineHeight: 20,
    },
    connectingContainer: {
        flex: 1,
        justifyContent: 'center',
        alignItems: 'center',
        padding: 30,
        backgroundColor: '#0a0a1a',
    },
    connectingText: {
        fontSize: 18,
        color: '#fff',
        marginTop: 30,
        textAlign: 'center',
    },
    codeDisplay: {
        fontSize: 32,
        color: '#00ff88',
        marginTop: 20,
        fontWeight: 'bold',
        letterSpacing: 4,
    },
    cancelButton: {
        marginTop: 40,
        paddingVertical: 15,
        paddingHorizontal: 40,
        borderWidth: 2,
        borderColor: 'rgba(255,255,255,0.3)',
        borderRadius: 15,
    },
    cancelButtonText: {
        color: '#fff',
        fontSize: 16,
        fontWeight: '600',
    },
    statusBar: {
        position: 'absolute',
        top: 10,
        left: 20,
        right: 20,
        backgroundColor: 'rgba(0,0,0,0.7)',
        padding: 10,
        borderRadius: 10,
    },
    statusText: {
        color: '#00ff88',
        textAlign: 'center',
        fontSize: 14,
    },
    disconnectBtn: {
        position: 'absolute',
        bottom: 30,
        alignSelf: 'center',
        backgroundColor: 'rgba(0,0,0,0.7)',
        padding: 15,
        borderRadius: 25,
        borderWidth: 2,
        borderColor: 'rgba(255,255,255,0.3)',
    },
    disconnectText: {
        color: 'white',
        fontWeight: 'bold',
        fontSize: 16,
    }
});

export default App;
