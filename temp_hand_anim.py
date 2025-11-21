def apply_hand_entrance_animation(base_frame, layer_img, anim_config, progress, hand_assets, context):
    """
    Applies various hand entrance animations (push, pull, gestures).
    
    Args:
        base_frame: The background frame (numpy array)
        layer_img: The layer image to animate (numpy array)
        anim_config: Animation configuration dict
        progress: Animation progress (0.0 to 1.0)
        hand_assets: Dict containing 'hand', 'hand_mask_inv', 'hand_ht', 'hand_wd'
        context: Dict with 'resize_wd', 'resize_ht', 'layer_pos'
        
    Returns:
        Composited frame
    """
    anim_type = anim_config.get('type', 'none')
    h, w = base_frame.shape[:2]
    layer_h, layer_w = layer_img.shape[:2]
    
    # Default hand assets
    hand = hand_assets.get('hand')
    hand_mask_inv = hand_assets.get('hand_mask_inv')
    hand_ht = hand_assets.get('hand_ht')
    hand_wd = hand_assets.get('hand_wd')
    
    # Layer position
    layer_x = context.get('layer_pos', {}).get('x', 0)
    layer_y = context.get('layer_pos', {}).get('y', 0)
    
    # Calculate center of the layer
    center_x = layer_x + layer_w // 2
    center_y = layer_y + layer_h // 2
    
    # Initialize result frame
    result = base_frame.copy()
    
    # Helper to draw hand
    def draw_hand(frame, x, y, rotation=0):
        if hand is None:
            return frame
            
        # Apply rotation if needed (simplified, rotation usually requires more complex matrix)
        # For now, we'll just position the hand
        
        return draw_hand_on_img(
            frame, hand, int(x), int(y),
            hand_mask_inv, hand_ht, hand_wd,
            h, w
        )

    # --- Animation Logic ---
    
    if anim_type == 'push_diagonal':
        # Push from top-left to position
        start_x = layer_x - layer_w
        start_y = layer_y - layer_h
        
        curr_x = int(start_x + (layer_x - start_x) * progress)
        curr_y = int(start_y + (layer_y - start_y) * progress)
        
        # Draw layer at current position
        # (Simplified: assuming layer moves with hand)
        # We need to clip and blend the layer manually here or use a helper
        # For now, let's assume we draw the layer at (curr_x, curr_y)
        
        # Hand follows the layer, positioned at bottom-right of the layer
        hand_x = curr_x + layer_w - hand_wd // 2
        hand_y = curr_y + layer_h - hand_ht // 2
        
        # Draw layer
        # ... (Implementation of layer drawing at curr_x, curr_y)
        
        # Draw hand
        result = draw_hand(result, hand_x, hand_y)

    elif anim_type == 'pull_down':
        # Pull down from top
        start_y = -layer_h
        curr_y = int(start_y + (layer_y - start_y) * progress)
        
        # Hand holds the bottom of the layer
        hand_x = center_x - hand_wd // 2
        hand_y = curr_y + layer_h - hand_ht // 4
        
        # Draw layer at (layer_x, curr_y)
        # ...
        
        result = draw_hand(result, hand_x, hand_y)

    elif anim_type == 'hand_from_bottom':
        # Hand pushes up from bottom
        start_y = h
        curr_y = int(start_y + (layer_y - start_y) * progress)
        
        hand_x = center_x - hand_wd // 2
        hand_y = curr_y + layer_h
        
        # Draw layer
        # ...
        
        result = draw_hand(result, hand_x, hand_y)
        
    elif anim_type == 'click':
        # Hand moves to center, clicks (scale effect), layer appears
        # Phase 1: Move hand to center (0.0 - 0.5)
        # Phase 2: Click (0.5 - 0.7)
        # Phase 3: Layer appears (0.7 - 1.0)
        
        if progress < 0.5:
            # Move in
            p = progress * 2
            start_hand_y = h
            target_hand_y = center_y
            curr_hand_y = int(start_hand_y + (target_hand_y - start_hand_y) * p)
            hand_x = center_x - hand_wd // 2
            result = draw_hand(result, hand_x, curr_hand_y)
        elif progress < 0.7:
            # Click (scale down slightly)
            # Just draw hand at center
            hand_x = center_x - hand_wd // 2
            hand_y = center_y
            result = draw_hand(result, hand_x, hand_y)
        else:
            # Layer appears, hand moves away
            # Draw layer
            # ...
            
            # Move hand out
            p = (progress - 0.7) / 0.3
            start_hand_y = center_y
            target_hand_y = h
            curr_hand_y = int(start_hand_y + (target_hand_y - start_hand_y) * p)
            hand_x = center_x - hand_wd // 2
            result = draw_hand(result, hand_x, curr_hand_y)

    # ... Add other types ...
    
    return result
