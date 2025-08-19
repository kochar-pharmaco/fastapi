#!/usr/bin/env python3
"""
Simple Claude 3.5 Sonnet with AWS SSO
Basic example for learning and building upon
"""

import boto3
import json

def call_claude(profile_name, prompt, temperature=0.7, max_tokens=1000):
    """
    Call Claude 3.5 Sonnet using AWS SSO profile
    
    Args:
        profile_name (str): AWS SSO profile name
        prompt (str): Question or text to send to Claude
        temperature (float): Response randomness (0.0-1.0)
        max_tokens (int): Maximum response length
    
    Returns:
        str: Claude's response text
    """
    
    # Create AWS session with SSO profile
    session = boto3.Session(profile_name=profile_name)
    bedrock = session.client('bedrock-runtime', region_name='us-east-1')
    
    # Prepare request
    body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": max_tokens,
        "temperature": temperature,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    }
    
    # Call Claude
    response = bedrock.invoke_model(
        modelId="anthropic.claude-3-5-sonnet-20240620-v1:0",
        body=json.dumps(body)
    )
    
    # Parse response
    result = json.loads(response['body'].read())
    return result['content'][0]['text']

# Example usage
if __name__ == "__main__":
    
    # Configuration
    PROFILE_NAME = "BedrockAccessOnly-474008983857" 
    
    # Simple example
    try:
        response = call_claude(
            profile_name=PROFILE_NAME,
            prompt="What is Python programming?",
            temperature=0.5,
            max_tokens=500
        )
        
        print("Claude Response:")
        print(response)
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure you have:")
        print("1. Configured AWS SSO")
        print("2. Valid profile name")
        print("3. Bedrock access permissions")

    # Interactive example
    print("\n" + "="*50)
    print("Interactive Mode (type 'quit' to exit)")
    
    while True:
        try:
            user_input = input("\nYour question: ")
            
            if user_input.lower() == 'quit':
                break
                
            response = call_claude(
                profile_name=PROFILE_NAME,
                prompt=user_input,
                temperature=0.7,
                max_tokens=1000
            )
            
            print(f"\nClaude: {response}")
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")