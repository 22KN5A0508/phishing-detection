import os
import sys
import importlib.util
import pandas as pd
import numpy as np
import pickle
import re
import tldextract
from collections import Counter
import math
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier, StackingClassifier
from sklearn.svm import SVC
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from imblearn.over_sampling import SMOTE

def shannon_entropy(s):
    """Calculate the entropy of a given string."""
    probabilities = [n_x/len(s) for x, n_x in Counter(s).items()]
    return -sum(p * math.log2(p) for p in probabilities)

def extract_features(url):
    features = []

    # URL Length
    features.append(len(url))

    # Count of dots in the URL
    features.append(url.count('.'))

    # Count of hyphens in the URL
    features.append(url.count('-'))

    # Count of special characters like '@', '?', '=', '_', '&', '%', '$', '#'
    special_chars = ['@', '?', '=', '_', '&', '%', '$', '#', '*', '!', '~', '+', '^', ';', ',', ':', 
    '/', '\\', '|', '[', ']', '{', '}', '(', ')', '`', '"', '\'', '<', '>', '€', '£', '¥']
    features.append(sum(url.count(char) for char in special_chars))

    # Check if URL contains an IP address
    features.append(1 if re.search(r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b', url) else 0)

    # Extract domain using tldextract
    extracted_url = tldextract.extract(url)
    domain = extracted_url.domain
    tld = extracted_url.suffix
    subdomain_count = extracted_url.subdomain.count('.')

    features.append(len(domain))
    features.append(len(tld))
    features.append(subdomain_count)

    # Count of digits in URL
    features.append(sum(c.isdigit() for c in url))

    # Check if URL contains 'https'
    features.append(1 if 'https' in url.lower() else 0)

    # Check if URL contains 'http' (but not https)
    features.append(1 if 'http' in url.lower() and 'https' not in url.lower() else 0)

    # Shannon Entropy (measures randomness)
    features.append(shannon_entropy(url))

    # Check for redirection (`//` after domain)
    features.append(1 if re.search(r"https?://[^/]+//", url) else 0)

    # Check if URL is a shortened link
    shorteners = [ 'bit.ly', 'tinyurl.com', 'goo.gl', 't.co', 'ow.ly', 'is.gd', 'buff.ly', 'adf.ly', 'shrtco.de', 'cut.ly', 
    'rebrand.ly', 'tr.im', 'cutt.ly', 'short.io', 'bl.ink', 'u.to', 'x.co', 's.id', 'tiny.cc', 'soo.gd', 
    'lnkd.in', 'qr.ae', 'sh.st', 'bc.vc', 'mcaf.ee', 'rb.gy', '2no.co', 'v.gd', 'ity.im', 'clck.ru', 'gg.gg', 
    'linklyhq.com', 'fur.ly', 'cutt.us', 'adcrun.ch', 'yourls.org', 'prettylinks.com', 'shortcm.li']
    features.append(1 if any(shortener in url for shortener in shorteners) else 0)

    # Check for `@` symbol
    features.append(1 if '@' in url else 0)

    # Check for presence of a port number
    features.append(1 if re.search(r":\\d+", url) else 0)

    # Check if HTTPS is in domain part
    features.append(1 if 'https' in domain else 0)

    # Check number of subdomains
    features.append(subdomain_count)

    # Favicon indicator
    features.append(1 if "favicon.ico" in url else 0)

    # Check if URL contains phishing keywords
    phishing_keywords = ['login', 'verify', 'account', 'update', 'password', 'confirm', 'service', 'support', 
    'security', 'authentication', 'customer', 'billing', 'signin', 'credential', 'user', 
    'dashboard', 'authorize', 'reset', 'recovery', 'safe', 'protection', 'access', 
    'alert', 'blocked', 'locked', 'unlock', 'notification', 'deactivate', 'reactivate',
    'bank', 'payment', 'transfer', 'money', 'refund', 'card', 'credit', 'debit', 
    'fraud', 'scam', 'funds', 'loan', 'kyc', 'insurance', 'wallet', 'transaction',
    'sbi', 'hdfc', 'icici', 'axis', 'kotak', 'yesbank', 'upi', 'paytm', 'gpay', 'phonepe',
    'amazon', 'flipkart', 'ebay', 'walmart', 'snapdeal', 'shopify',
    'paypal', 'venmo', 'stripe', 'zelle', 'payoneer',
    'email', 'verification', 'hotmail', 'outlook', 'yahoo', 'rediff', 'zoho', 'icloud', 
    'facebook', 'twitter', 'instagram', 'linkedin', 'whatsapp', 'messenger',
    'xbox', 'playstation', 'steam', 'epicgames', 'netflix', 'primevideo', 'disneyplus',
    'aadhar', 'aadhaar', 'passport', 'visa', 'gov', 'irs', 'socialsecurity', 'taxrefund', 'pan',
    'dropbox', 'onedrive', 'gdrive', 'sharepoint', 'zoom', 'microsoft', 'office365', 
    'secure', 'auth', 'otp', 'passcode', '2fa', 'key', 'pin', 'resetpassword', 
    'recovery', 'phish', 'spoof', 'fake', 'malware', 'ransomware']
    features.append(sum(1 for word in phishing_keywords if word in url.lower()))

    # Request URL heuristic
    features.append(1 if 'request_url' in url.lower() else 0)

    # Anchor heuristic
    features.append(1 if 'anchor' in url.lower() else 0)

    # Script & Link heuristic
    features.append(1 if 'script' in url.lower() or 'link' in url.lower() else 0)

    # SFH (Server Form Handling)
    features.append(1 if 'sfh' in url.lower() else 0)

    # Mailto detection
    features.append(1 if 'mailto:' in url.lower() else 0)

    # iFrame detection
    features.append(1 if 'iframe' in url.lower() else 0)

    # Ratio of digits in domain name
    features.append(sum(c.isdigit() for c in domain) / max(len(domain), 1))
    
    # Presence of sensitive words in subdomain
    features.append(sum(1 for word in phishing_keywords if word in extracted_url.subdomain.lower()))
    
    # Length of entire URL path
    features.append(len(url))
    
    # Count of slashes in URL
    features.append(url.count('/'))
    
    # Count of equal signs in URL (query parameters)
    features.append(url.count('='))
    
    return features

# Testing with a sample URL
sample_url = "https://secure-login.bank-verify.com/account?update=password"
features_preview = extract_features(sample_url)
print("Feature vector for sample URL:", features_preview)