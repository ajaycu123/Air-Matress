# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0.

from awscrt import mqtt
import sys
import threading
import time
from uuid import uuid4
import json
import Adafruit_DHT
import RPi.GPIO as GPIO

# This sample uses the Message Broker for AWS IoT to send and receive messages
# through an MQTT connection. On startup, the device connects to the server,
# subscribes to a topic, and begins publishing messages to that topic.
# The device should receive those same messages back from the message broker,
# since it is subscribed to that same topic.

# AWS MQTT Parameters
aws_endpoint = "a3ic1k7itt4ynl-ats.iot.ap-northeast-1.amazonaws.com"
pub_topic = "ra_pi_pub"
sub_topic = "ra_pi_sub"


# Parse arguments
import command_line_utils;
cmdUtils = command_line_utils.CommandLineUtils("PubSub - Send and recieve messages through an MQTT connection.")
cmdUtils.add_common_mqtt_commands()
cmdUtils.add_common_topic_message_commands()
cmdUtils.add_common_proxy_commands()
cmdUtils.add_common_logging_commands()
cmdUtils.register_command("key", "<path>", "Path to your key in PEM format.",default="/home/pi/certs/Ajay_pri1a095-private.pem.key")
cmdUtils.register_command("cert", "<path>", "Path to your client certificate in PEM format.", default = "/home/pi/certs/AJAY095-certificate.pem.crt")
cmdUtils.register_command("ca_file", "<path>", "Path to your Root CA", default = "/home/pi/certs/Ajay_AmazonRootCA1.pem")
cmdUtils.register_command("port", "<int>", "Connection port. AWS IoT supports 443 and 8883 (optional, default=auto).", type=int)
cmdUtils.register_command("client_id", "<str>", "Client ID to use for MQTT connection (optional, default='test-*').", default="test-" + str(uuid4()))
cmdUtils.register_command("count", "<int>", "The number of messages to send (optional, default='10').", default=10, type=int)
cmdUtils.register_command("is_ci", "<str>", "If present the sample will run in CI mode (optional, default='None')")
cmdUtils.register_command("topic", "<str>", "topic", default = "ra_pi_pub")
cmdUtils.register_command("endpoint", "<str>", "Endpoint", default = aws_endpoint)
# Needs to be called so the command utils parse the commands
cmdUtils.get_args()

received_count = 0
received_all_event = threading.Event()
is_ci = cmdUtils.get_command("is_ci", None) != None


# Parameters

dht_pin = 4
moisture_pin = 3
ldr_pin = 2
relay_pin = 17

motor_a1 = 23
motor_a2 = 24

manual_operation = False
shade_expansion_status = False

# Stop expanding or retracting shade
def stop_shade():
    print("stop shade")
    GPIO.output(motor_a1, GPIO.LOW)
    GPIO.output(motor_a2, GPIO.LOW)
    
# expand sun shade
def shade_expand():
    print("shade expand")
    global shade_expansion_status
    shade_expansion_status = True
    
    GPIO.output(motor_a1, GPIO.HIGH)
    GPIO.output(motor_a2, GPIO.LOW)
    threading.Timer(10, stop_shade).start()
    
# retract sun shade
def shade_retract():
    print("shade retract")
    global shade_expansion_status
    shade_expansion_status = False
    
    GPIO.output(motor_a1, GPIO.LOW)
    GPIO.output(motor_a2, GPIO.HIGH)
    threading.Timer(10, stop_shade).start()


# Callback when connection is accidentally lost.
def on_connection_interrupted(connection, error, **kwargs):
    print("Connection interrupted. error: {}".format(error))


# Callback when an interrupted connection is re-established.
def on_connection_resumed(connection, return_code, session_present, **kwargs):
    print("Connection resumed. return_code: {} session_present: {}".format(return_code, session_present))

    if return_code == mqtt.ConnectReturnCode.ACCEPTED and not session_present:
        print("Session did not persist. Resubscribing to existing topics...")
        resubscribe_future, _ = connection.resubscribe_existing_topics()

        # Cannot synchronously wait for resubscribe result because we're on the connection's event-loop thread,
        # evaluate result with a callback instead.
        resubscribe_future.add_done_callback(on_resubscribe_complete)


def on_resubscribe_complete(resubscribe_future):
        resubscribe_results = resubscribe_future.result()
        
        print("Resubscribe results: {}".format(resubscribe_results))

        for topic, qos in resubscribe_results['topics']:
            if qos is None:
                sys.exit("Server rejected resubscribe to topic: {}".format(topic))


# Callback when the subscribed topic receives a message
def on_message_received(topic, payload, dup, qos, retain, **kwargs):
    print("Received message from topic '{}': {}".format(topic, payload))
    payload_json = json.loads(payload)
    
    print(payload_json.get("motor_status"))
    
    global manual_operations
    global shade_expansion_status
    
    if payload_json.get("manual_operation") != None:
        manual_operation = payload_json["manual_operation"]

    
    if(manual_operation):
        # Turning on Relay 
        if payload_json.get("motor_status") != None:
            if payload_json["motor_status"] == True:
                print("Motor on")
                GPIO.output(relay_pin, GPIO.LOW)
            else:
                print("Motor off")
                GPIO.output(relay_pin, GPIO.HIGH)
        
        # retracting or expanding manually
        if payload_json.get("shade_status") != None:
            if payload_json["shade_status"] and not shade_expansion_status:
                shade_expand()
            elif shade_expansion_status:
                shade_retract()
    

if __name__ == '__main__':
    print("main")
    
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(moisture_pin, GPIO.IN)
    GPIO.setup(ldr_pin, GPIO.IN)
    GPIO.setup(motor_a1, GPIO.OUT)
    GPIO.setup(motor_a2, GPIO.OUT)
    GPIO.setup(relay_pin, GPIO.OUT)
    GPIO.output(relay_pin, GPIO.HIGH)
    
    mqtt_connection = cmdUtils.build_mqtt_connection(on_connection_interrupted, on_connection_resumed)

    if is_ci == False:
        print("Connecting to {} with client ID '{}'...".format(
            cmdUtils.get_command(cmdUtils.m_cmd_endpoint), cmdUtils.get_command("client_id")))
    else:
        print("Connecting to endpoint with client ID")
    connect_future = mqtt_connection.connect()

    # Future.result() waits until a result is available
    connect_future.result()
    print("Connected!")

    message_count = cmdUtils.get_command("count")
    message_topic = cmdUtils.get_command(cmdUtils.m_cmd_topic)
    message_string = cmdUtils.get_command(cmdUtils.m_cmd_message)

    # Subscribe
    print("Subscribing to topic '{}'...".format(sub_topic))
    subscribe_future, packet_id = mqtt_connection.subscribe(
        topic=sub_topic,
        qos=mqtt.QoS.AT_LEAST_ONCE,
        callback=on_message_received)

    subscribe_result = subscribe_future.result()
    print("Subscribed with {}".format(str(subscribe_result['qos'])))
    
    try:
        while True:
            print("Manual value in main is", manual_operation)
            
            # Read values from sensors
            humidity, temperature = Adafruit_DHT.read_retry(11, dht_pin)
            
            soil_moisture = False if GPIO.input(moisture_pin) else True
            
            light = False if GPIO.input(ldr_pin) else True
            
            
            if(not manual_operation):
                # Sunshade 
                if(temperature > 30.0 and light):
                    if not shade_expansion_status:
                        shade_expand()
                    
                if(temperature < 28 and not light):
                    if shade_expansion_status:
                        shade_retract()
                
                # Water pump
                if(not soil_moisture):
                    GPIO.output(relay_pin, GPIO.LOW)
                else:
                    GPIO.output(relay_pin, GPIO.HIGH)
                    
            
            print('Temp={0:0.1f}*C  Humidity={1:0.1f}%'.format(temperature, humidity))
        
            # Publish message to server
        
            message = {"temp" : temperature, "hum" : humidity, "soil" : soil_moisture, "light" : light}
            print("Publishing message to topic '{}': {}".format(message_topic, message))
            message_json = json.dumps(message)
            mqtt_connection.publish(
                topic=message_topic,
                payload=message_json,
                qos=mqtt.QoS.AT_LEAST_ONCE)
            time.sleep(1)
    finally:
        print("GPIO Cleanup")
        GPIO.cleanup()


    # Wait for all messages to be received.
    # This waits forever if count was set to 0.
    if message_count != 0 and not received_all_event.is_set():
        print("Waiting for all messages to be received...")

    received_all_event.wait()
    print("{} message(s) received.".format(received_count))

    # Disconnect
    print("Disconnecting...")
    disconnect_future = mqtt_connection.disconnect()
    disconnect_future.result()
    print("Disconnected!")
