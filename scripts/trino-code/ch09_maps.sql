SELECT split_to_map('userid=1234&reftype=email&device=mobile', '&', '=') AS params,
       element_at(split_to_map('userid=1234&reftype=email&device=mobile', '&', '='), 'device') AS device,
       split_to_multimap('userid=1234&device=mobile&device=desktop', '&', '=')['device'] AS devices;
