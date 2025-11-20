

def draw_push_object(variables, push_config, target_layer_config):
    """
    Anime le déplacement d'un objet (push) d'une position de départ vers une position finale.
    La main push est visible au-dessus de l'objet pendant le mouvement.
    
    Args:
        variables: AllVariables object with scene configuration
        push_config: Configuration du push avec:
            - start_position: Position de départ {'x': x, 'y': y}
            - end_position: Position finale {'x': x, 'y': y}
            - duration: Durée de l'animation en secondes
            - easing: Fonction d'easing ('linear', 'ease_in', 'ease_out', 'ease_in_out')
            - hand_offset: Offset de la main par rapport à l'objet {'x': x, 'y': y}
        target_layer_config: Configuration du layer à déplacer (shape ou image)
    """
    # Extraire la configuration
    start_pos = push_config.get('start_position', {'x': 100, 'y': 500})
    end_pos = push_config.get('end_position', {'x': 800, 'y': 500})
    duration = push_config.get('duration', 2.0)
    easing = push_config.get('easing', 'ease_out')
    hand_offset = push_config.get('hand_offset', {'x': -80, 'y': -50})
    
    # Charger la main push
    push_hand_path = 'docs/push_hand.png'
    push_hand_mask_path = 'docs/push_hand_mask.png'
    
    if not os.path.exists(push_hand_path):
        print(f"  ⚠️ Push hand not found at {push_hand_path}, skipping push animation")
        return
    
    push_hand = cv2.imread(push_hand_path, cv2.IMREAD_UNCHANGED)
    push_hand_mask = cv2.imread(push_hand_mask_path, cv2.IMREAD_GRAYSCALE)
    
    if push_hand is None or push_hand_mask is None:
        print(f"  ⚠️ Could not load push hand assets")
        return
    
    # Préparer la main push
    if len(push_hand.shape) == 3 and push_hand.shape[2] == 4:
        # RGBA - extraire BGR et utiliser le canal alpha
        push_hand_bgr = push_hand[:, :, :3]
        push_hand_alpha = push_hand[:, :, 3]
    else:
        push_hand_bgr = push_hand
        push_hand_alpha = push_hand_mask
    
    # Créer le masque inversé pour overlay
    push_hand_mask_inv = 255 - push_hand_mask
    push_hand_mask_inv = push_hand_mask_inv / 255.0
    push_hand_mask_inv_3ch = np.stack([push_hand_mask_inv] * 3, axis=2)
    
    hand_ht, hand_wd = push_hand_bgr.shape[:2]
    
    # Générer ou charger l'objet à pousser
    layer_type = target_layer_config.get('type', 'shape')
    
    if layer_type == 'shape':
        # Render shape
        shape_config = target_layer_config.get('shape_config', {})
        shape_config['shape'] = target_layer_config.get('shape', 'rectangle')
        object_img = render_shape_to_image(shape_config, variables.resize_wd, variables.resize_ht)
    elif layer_type == 'image':
        # Load image
        image_path = target_layer_config.get('image_path', '')
        if os.path.exists(image_path):
            object_img = cv2.imread(image_path)
            if object_img is not None:
                # Resize if needed
                scale = target_layer_config.get('scale', 1.0)
                if scale != 1.0:
                    new_w = int(object_img.shape[1] * scale)
                    new_h = int(object_img.shape[0] * scale)
                    object_img = cv2.resize(object_img, (new_w, new_h))
        else:
            print(f"  ⚠️ Image not found: {image_path}")
            return
    else:
        print(f"  ⚠️ Unsupported layer type for push: {layer_type}")
        return
    
    if object_img is None:
        print(f"  ⚠️ Could not generate object for push")
        return
    
    obj_h, obj_w = object_img.shape[:2]
    
    # Calculer le nombre de frames
    num_frames = int(duration * variables.frame_rate)
    
    print(f"  🫸 Animation push: {num_frames} frames sur {duration}s")
    print(f"    Position: ({start_pos['x']}, {start_pos['y']}) -> ({end_pos['x']}, {end_pos['y']})")
    print(f"    Objet: {obj_w}x{obj_h}, Main: {hand_wd}x{hand_ht}")
    
    # Animer le mouvement
    for frame_idx in range(num_frames):
        # Calculer le progrès avec easing
        t = frame_idx / max(num_frames - 1, 1)
        
        # Appliquer easing (utiliser la fonction existante)
        if easing == 'ease_in':
            t_eased = t * t
        elif easing == 'ease_out':
            t_eased = 1 - (1 - t) * (1 - t)
        elif easing == 'ease_in_out':
            if t < 0.5:
                t_eased = 2 * t * t
            else:
                t_eased = 1 - 2 * (1 - t) * (1 - t)
        else:  # linear
            t_eased = t
        
        # Interpoler la position
        current_x = int(start_pos['x'] + (end_pos['x'] - start_pos['x']) * t_eased)
        current_y = int(start_pos['y'] + (end_pos['y'] - start_pos['y']) * t_eased)
        
        # Créer frame avec fond blanc
        frame = np.ones((variables.resize_ht, variables.resize_wd, 3), dtype=np.uint8) * 255
        
        # Placer l'objet à la position actuelle
        obj_x1 = max(0, current_x)
        obj_y1 = max(0, current_y)
        obj_x2 = min(variables.resize_wd, current_x + obj_w)
        obj_y2 = min(variables.resize_ht, current_y + obj_h)
        
        # Calculer la région source
        src_x1 = max(0, -current_x)
        src_y1 = max(0, -current_y)
        src_x2 = src_x1 + (obj_x2 - obj_x1)
        src_y2 = src_y1 + (obj_y2 - obj_y1)
        
        # Copier l'objet (seulement les pixels non-blancs)
        if obj_x2 > obj_x1 and obj_y2 > obj_y1:
            obj_region = object_img[src_y1:src_y2, src_x1:src_x2]
            # Masque: pixels non-blancs
            obj_mask = np.any(obj_region < 250, axis=2)
            frame[obj_y1:obj_y2, obj_x1:obj_x2][obj_mask] = obj_region[obj_mask]
        
        # Placer la main push à la position de l'objet + offset
        hand_x = current_x + hand_offset['x']
        hand_y = current_y + hand_offset['y']
        
        # Overlay de la main
        hand_x1 = max(0, hand_x)
        hand_y1 = max(0, hand_y)
        hand_x2 = min(variables.resize_wd, hand_x + hand_wd)
        hand_y2 = min(variables.resize_ht, hand_y + hand_ht)
        
        # Source region pour la main
        hand_src_x1 = max(0, -hand_x)
        hand_src_y1 = max(0, -hand_y)
        hand_src_x2 = hand_src_x1 + (hand_x2 - hand_x1)
        hand_src_y2 = hand_src_y1 + (hand_y2 - hand_y1)
        
        # Appliquer la main avec transparence
        if hand_x2 > hand_x1 and hand_y2 > hand_y1:
            hand_region = push_hand_bgr[hand_src_y1:hand_src_y2, hand_src_x1:hand_src_x2]
            hand_mask_region = push_hand_mask_inv_3ch[hand_src_y1:hand_src_y2, hand_src_x1:hand_src_x2]
            
            # Blend
            frame[hand_y1:hand_y2, hand_x1:hand_x2] = (
                frame[hand_y1:hand_y2, hand_x1:hand_x2] * hand_mask_region + hand_region
            ).astype(np.uint8)
        
        # Appliquer watermark si spécifié
        if variables.watermark_path:
            frame = apply_watermark(
                frame,
                variables.watermark_path,
                variables.watermark_position,
                variables.watermark_opacity,
                variables.watermark_scale
            )
        
        # Écrire la frame
        variables.video_object.write(frame)
        variables.frames_written += 1
    
    # Écrire quelques frames finales sans la main
    final_frame = np.ones((variables.resize_ht, variables.resize_wd, 3), dtype=np.uint8) * 255
    obj_x1 = max(0, end_pos['x'])
    obj_y1 = max(0, end_pos['y'])
    obj_x2 = min(variables.resize_wd, end_pos['x'] + obj_w)
    obj_y2 = min(variables.resize_ht, end_pos['y'] + obj_h)
    src_x1 = max(0, -end_pos['x'])
    src_y1 = max(0, -end_pos['y'])
    src_x2 = src_x1 + (obj_x2 - obj_x1)
    src_y2 = src_y1 + (obj_y2 - obj_y1)
    
    if obj_x2 > obj_x1 and obj_y2 > obj_y1:
        obj_region = object_img[src_y1:src_y2, src_x1:src_x2]
        obj_mask = np.any(obj_region < 250, axis=2)
        final_frame[obj_y1:obj_y2, obj_x1:obj_x2][obj_mask] = obj_region[obj_mask]
    
    if variables.watermark_path:
        final_frame = apply_watermark(
            final_frame,
            variables.watermark_path,
            variables.watermark_position,
            variables.watermark_opacity,
            variables.watermark_scale
        )
    
    NUM_FINAL_FRAMES = 10
    for _ in range(NUM_FINAL_FRAMES):
        variables.video_object.write(final_frame)
        variables.frames_written += 1
    
    print(f"  ✅ Push animation terminée: {num_frames + NUM_FINAL_FRAMES} frames total")

