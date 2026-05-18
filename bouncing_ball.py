from manim import *
import numpy as np

def ease_out_sine(t):
    return np.sin(t * np.pi / 2.0)

def get_gemini_sparkle(scale=1.0):
    sparkle = VMobject()
    points = [
        [scale * np.cos(theta)**3, scale * np.sin(theta)**3, 0.0]
        for theta in np.linspace(0, 2 * np.pi, 80)
    ]
    sparkle.set_points_as_corners(points)
    sparkle.set_fill("#ff6b35", opacity=1.0)
    sparkle.set_color_by_gradient("#ff6b35", "#ffaa70")
    sparkle.set_stroke(color=WHITE, width=2.0)
    return sparkle

class BouncingBall(MovingCameraScene):
    def construct(self):
        np.random.seed(42)
        self.camera.background_color = "#0d1117"
        y_ground = -2.8
        R = 0.35
        y_ground_contact = y_ground + R
        
        heights = np.array([2.8, 2.2, 1.7, 1.3, 1.0, 0.7, 0.45])
        
        sqrt_h = np.sqrt(heights)
        sum_sqrt_h = np.sum(sqrt_h)
        total_time = 14.0
        durations = total_time * (sqrt_h / sum_sqrt_h)
        
        cum_times = np.zeros(8)
        for i in range(7):
            cum_times[i+1] = cum_times[i] + durations[i]
            
        x_coords = -6.0 + 12.0 * (cum_times / total_time)
        
        ground_contacts = np.zeros((8, 3))
        for j in range(8):
            ground_contacts[j] = np.array([x_coords[j], y_ground_contact, 0.0])
            
        peaks = np.zeros((7, 3))
        for i in range(7):
            x_mid = 0.5 * (x_coords[i] + x_coords[i+1])
            y_peak = y_ground_contact + heights[i]
            peaks[i] = np.array([x_mid, y_peak, 0.0])
            
        control_points = np.zeros((7, 3))
        for i in range(7):
            control_points[i] = np.array([peaks[i][0], 2.0 * peaks[i][1] - y_ground_contact, 0.0])

        def get_ball_position_at_time(t_val):
            t_val = np.clip(t_val, 0.0, total_time)
            i = 0
            for idx in range(7):
                if cum_times[idx] <= t_val <= cum_times[idx+1]:
                    i = idx
                    break
            else:
                if t_val < cum_times[0]: i = 0
                else: i = 6
            u = (t_val - cum_times[i]) / durations[i]
            u = np.clip(u, 0.0, 1.0)
            return (1 - u)**2 * ground_contacts[i] + 2 * (1 - u) * u * control_points[i] + u**2 * ground_contacts[i+1]

        N_steps = 2000
        t_vals = np.linspace(0, total_time, N_steps)
        dist_lookup = np.zeros(N_steps)
        curr_dist = 0.0
        prev_pos = get_ball_position_at_time(0.0)
        for idx in range(1, N_steps):
            curr_pos = get_ball_position_at_time(t_vals[idx])
            curr_dist += np.linalg.norm(curr_pos - prev_pos)
            dist_lookup[idx] = curr_dist
            prev_pos = curr_pos

        def get_distance_at_time(t_val):
            return np.interp(t_val, t_vals, dist_lookup)

        ground_glow = Line(
            start=[-7.5, y_ground, 0.0],
            end=[7.5, y_ground, 0.0],
            color="#00ffff",
            stroke_width=10,
            stroke_opacity=0.25
        )
        ground_core = Line(
            start=[-7.5, y_ground, 0.0],
            end=[7.5, y_ground, 0.0],
            color="#00ffff",
            stroke_width=3.5
        )
        self.add(ground_glow, ground_core)
        
        shadow = Ellipse(
            width=0.7,
            height=0.15,
            fill_color="#00ffff",
            fill_opacity=0.45,
            stroke_width=0
        )
        shadow.move_to([-6.0, y_ground, 0.0])
        self.add(shadow)
        
        dots = VGroup()
        for j in range(8):
            dot = Dot(
                point=[x_coords[j], y_ground, 0.0],
                radius=0.08,
                color="#ff6b35",
                fill_opacity=0.0,
                stroke_width=0
            )
            dots.add(dot)
        self.add(dots)
        
        ball_template = VGroup(
            Circle(
                radius=R,
                fill_color="#ff6b35",
                fill_opacity=1.0,
                stroke_color="#ffaa70",
                stroke_width=3.5
            ),
            Circle(
                radius=R * 0.20,
                fill_color=WHITE,
                fill_opacity=0.55,
                stroke_width=0
            ).shift(LEFT * 0.11 + UP * 0.11)
        )
        
        ball = ball_template.copy()
        ball.move_to([-6.0, y_ground_contact, 0.0])
        self.add(ball)

        bounce_tracker = ValueTracker(0)

        def get_counter_group():
            val = int(bounce_tracker.get_value())
            label = Text("Bounces", font="Arial", color="#a0a0a0").scale(0.35)
            number = Text(str(val), font="Arial", weight=BOLD, color=WHITE).scale(0.65)
            number.next_to(label, DOWN, buff=0.1)
            group = VGroup(label, number)
            group.to_corner(UR, buff=0.5)
            return group

        counter_display = always_redraw(get_counter_group)
        self.add(counter_display)

        dt = 0.065
        time_tracker = ValueTracker(0.0)
        self.add(time_tracker)

        def update_bounce_tracker(tracker):
            t = time_tracker.get_value()
            count = 0
            for idx in range(1, 8):
                if t >= cum_times[idx]:
                    count = idx
            tracker.set_value(count)

        bounce_tracker.add_updater(update_bounce_tracker)
        self.add(bounce_tracker)

        telemetry_bg = RoundedRectangle(
            corner_radius=0.1,
            height=1.5,
            width=3.8,
            fill_color="#0d1117",
            fill_opacity=0.8,
            stroke_color="#ffaa70",
            stroke_width=1.5
        ).to_corner(UL, buff=0.4)
        self.add(telemetry_bg)
        
        def get_telemetry_texts():
            t = time_tracker.get_value()
            t = np.clip(t, 0.0, total_time)
            
            i = 0
            for idx in range(7):
                if cum_times[idx] <= t <= cum_times[idx+1]:
                    i = idx
                    break
            else:
                if t < cum_times[0]: i = 0
                else: i = 6
                
            u = (t - cum_times[i]) / durations[i]
            u = np.clip(u, 0.0, 1.0)
            
            y0 = ground_contacts[i][1]
            y1 = control_points[i][1]
            y2 = ground_contacts[i+1][1]
            dy_du = 2.0 * (1.0 - u) * (y1 - y0) + 2.0 * u * (y2 - y1)
            v_y = dy_du / durations[i]
            v_x = 12.0 / total_time
            speed = np.sqrt(v_x**2 + v_y**2)
            distance = get_distance_at_time(t)
            
            title = Text("FLIGHT TELEMETRY", font="Arial", color="#a0a0a0").scale(0.24)
            title.move_to(telemetry_bg.get_top() + DOWN * 0.15)
            
            time_text = Text(f"TIME: {t:.2f} s", font="Arial", weight=BOLD, color=WHITE).scale(0.35)
            dist_text = Text(f"DIST: {distance:.2f} m", font="Arial", weight=BOLD, color=WHITE).scale(0.35)
            speed_text = Text(f"SPEED: {speed:.2f} m/s", font="Arial", weight=BOLD, color=WHITE).scale(0.35)
            
            time_text.move_to(telemetry_bg.get_left() + RIGHT * 0.4 + UP * 0.35, aligned_edge=LEFT)
            dist_text.move_to(telemetry_bg.get_left() + RIGHT * 0.4 + DOWN * 0.05, aligned_edge=LEFT)
            speed_text.move_to(telemetry_bg.get_left() + RIGHT * 0.4 + DOWN * 0.45, aligned_edge=LEFT)
            
            return VGroup(title, time_text, dist_text, speed_text)
            
        telemetry_display = always_redraw(get_telemetry_texts)
        self.add(telemetry_display)

        energy_bg = RoundedRectangle(
            corner_radius=0.1,
            height=1.2,
            width=3.8,
            fill_color="#0d1117",
            fill_opacity=0.8,
            stroke_color="#00ffff",
            stroke_width=1.5
        ).next_to(telemetry_bg, RIGHT, buff=0.4).align_to(telemetry_bg, UP)
        self.add(energy_bg)
        
        def get_energy_bars():
            t = time_tracker.get_value()
            t = np.clip(t, 0.0, total_time)
            
            i = 0
            for idx in range(7):
                if cum_times[idx] <= t <= cum_times[idx+1]:
                    i = idx
                    break
            else:
                if t < cum_times[0]: i = 0
                else: i = 6
                
            u = (t - cum_times[i]) / durations[i]
            u = np.clip(u, 0.0, 1.0)
            
            pos_arc = (1 - u)**2 * ground_contacts[i] + 2 * (1 - u) * u * control_points[i] + u**2 * ground_contacts[i+1]
            
            y0 = ground_contacts[i][1]
            y1 = control_points[i][1]
            y2 = ground_contacts[i+1][1]
            dy_du = 2.0 * (1.0 - u) * (y1 - y0) + 2.0 * u * (y2 - y1)
            v_y = dy_du / durations[i]
            
            g = 9.8
            h = max(0.0, pos_arc[1] - y_ground_contact)
            PE = g * h
            KE = 0.5 * (v_y ** 2)
            E_max = g * heights[0]
            
            frac_pe = np.clip(PE / E_max, 0.0, 1.0)
            frac_ke = np.clip(KE / E_max, 0.0, 1.0)
            
            w_max = 2.4
            
            pe_bar = Rectangle(
                width=max(0.05, w_max * frac_pe),
                height=0.18,
                fill_color="#00ffff",
                fill_opacity=0.85,
                stroke_width=0
            ).align_to(energy_bg.get_left() + RIGHT * 1.1, LEFT)
            
            ke_bar = Rectangle(
                width=max(0.05, w_max * frac_ke),
                height=0.18,
                fill_color="#ff6b35",
                fill_opacity=0.85,
                stroke_width=0
            ).align_to(energy_bg.get_left() + RIGHT * 1.1, LEFT)
            
            pe_label = Text("PE", font="Arial", weight=BOLD, color="#00ffff").scale(0.32)
            ke_label = Text("KE", font="Arial", weight=BOLD, color="#ff6b35").scale(0.32)
            
            pe_label.move_to(energy_bg.get_left() + RIGHT * 0.5 + UP * 0.25)
            pe_bar.move_to(energy_bg.get_left() + RIGHT * 1.0 + UP * 0.25, aligned_edge=LEFT)
            
            ke_label.move_to(energy_bg.get_left() + RIGHT * 0.5 + DOWN * 0.25)
            ke_bar.move_to(energy_bg.get_left() + RIGHT * 1.0 + DOWN * 0.25, aligned_edge=LEFT)
            
            title = Text("MECHANICAL ENERGY SYSTEM", font="Arial", color="#a0a0a0").scale(0.24)
            title.move_to(energy_bg.get_top() + DOWN * 0.15)
            
            return VGroup(title, pe_label, pe_bar, ke_label, ke_bar)
            
        energy_display = always_redraw(get_energy_bars)
        self.add(energy_display)

        gravity_arrow = always_redraw(lambda: Arrow(
            start=ball.get_center(),
            end=ball.get_center() + DOWN * 0.8,
            color="#39ff14",
            stroke_width=3,
            buff=0.0,
            max_tip_length_to_length_ratio=0.35
        ))
        self.add(gravity_arrow)

        preview_arc = VMobject()
        
        def update_preview_arc(mob):
            t = time_tracker.get_value()
            t = np.clip(t, 0.0, total_time)
            i = 0
            for idx in range(7):
                if cum_times[idx] <= t <= cum_times[idx+1]:
                    i = idx
                    break
            else:
                if t < cum_times[0]: i = 0
                else: i = 6
                
            u_curr = (t - cum_times[i]) / durations[i]
            u_curr = np.clip(u_curr, 0.0, 1.0)
            
            pts_ahead = [
                (1 - u)**2 * ground_contacts[i] + 2 * (1 - u) * u * control_points[i] + u**2 * ground_contacts[i+1]
                for u in np.linspace(u_curr, 1.0, 20)
            ]
            
            temp = VMobject()
            temp.set_points_as_corners(pts_ahead)
            dashed = DashedVMobject(temp, num_dashes=12, dashed_ratio=0.5)
            dashed.set_color("#00ffff")
            dashed.set_opacity(0.4)
            dashed.set_stroke(width=2.5)
            mob.become(dashed)

        preview_arc.add_updater(update_preview_arc)
        self.add(preview_arc)

        def spawn_sparks(pos, t_spawn):
            sparks = VGroup()
            num_sparks = 10
            spark_vels = []
            
            for k in range(num_sparks):
                angle = np.random.uniform(0.15 * np.pi, 0.85 * np.pi)
                speed = np.random.uniform(1.8, 4.0)
                vel = np.array([speed * np.cos(angle), speed * np.sin(angle), 0.0])
                spark_vels.append(vel)
                
                color = np.random.choice(["#ff6b35", "#ffaa70", "#00ffff", "#ffffff"])
                dot = Dot(point=pos.copy(), radius=0.045, color=color)
                sparks.add(dot)
                
            self.add(sparks)
            
            def update_particles(mob):
                t = time_tracker.get_value()
                age = t - t_spawn
                if age < 0: age = 0
                
                if age > 0.45:
                    mob.clear_updaters()
                    self.remove(mob)
                    return
                    
                opacity = max(0.0, 1.0 - (age / 0.45))
                for idx, dot in enumerate(mob):
                    new_pos = pos + spark_vels[idx] * age + 0.5 * np.array([0.0, -8.0, 0.0]) * (age ** 2)
                    dot.move_to(new_pos)
                    dot.set_opacity(opacity)
            
            sparks.add_updater(update_particles)

        def update_ball(mob):
            t = time_tracker.get_value()
            t = np.clip(t, 0.0, total_time)
            
            closest_contact = min(cum_times, key=lambda tc: abs(t - tc))
            dist = abs(t - closest_contact)
            
            i = 0
            for idx in range(7):
                if cum_times[idx] <= t <= cum_times[idx+1]:
                    i = idx
                    break
            else:
                if t < cum_times[0]:
                    i = 0
                else:
                    i = 6
                    
            u = (t - cum_times[i]) / durations[i]
            u = np.clip(u, 0.0, 1.0)
            
            pos_arc = (1 - u)**2 * ground_contacts[i] + 2 * (1 - u) * u * control_points[i] + u**2 * ground_contacts[i+1]
            
            y0 = ground_contacts[i][1]
            y1 = control_points[i][1]
            y2 = ground_contacts[i+1][1]
            dy_du = 2.0 * (1.0 - u) * (y1 - y0) + 2.0 * u * (y2 - y1)
            v_y = dy_du / durations[i]
            v_max = 2.0 * (peaks[0][1] - y_ground_contact) / durations[0]
            
            if v_y > 0:
                S_y_air = 1.0 + 0.125 * (v_y / v_max)
                S_x_air = 1.0 - 0.08 * (v_y / v_max)
            else:
                S_y_air = 1.0 - 0.08 * (abs(v_y) / v_max)
                S_x_air = 1.0 + 0.05 * (abs(v_y) / v_max)
                
            if dist < dt:
                tc = closest_contact
                j = list(cum_times).index(tc)
                
                if j == 0:
                    h_eff = heights[0]
                elif j == 7:
                    h_eff = heights[6]
                else:
                    h_eff = 0.5 * (heights[j-1] + heights[j])
                    
                A = 0.32 * (h_eff / 2.8)
                v_progress = (t - (tc - dt)) / (2.0 * dt)
                w = np.sin(v_progress * np.pi)
                
                S_y_squash = 1.0 - A
                S_x_squash = 1.0 + A
                
                S_y = (1.0 - w) * S_y_air + w * S_y_squash
                S_x = (1.0 - w) * S_x_air + w * S_x_squash
                
                pos_x = -6.0 + 12.0 * (t / total_time)
                pos_y_ground = y_ground + R * S_y
                pos_y = (1.0 - w) * pos_arc[1] + w * pos_y_ground
                position = np.array([pos_x, pos_y, 0.0])
            else:
                S_y = S_y_air
                S_x = S_x_air
                position = pos_arc
                
            deformed_ball = ball_template.copy()
            deformed_ball.stretch_to_fit_width(2.0 * R * S_x)
            deformed_ball.stretch_to_fit_height(2.0 * R * S_y)
            deformed_ball.move_to(position)
            mob.become(deformed_ball)

        def update_shadow(mob):
            t = time_tracker.get_value()
            t = np.clip(t, 0.0, total_time)
            
            closest_contact = min(cum_times, key=lambda tc: abs(t - tc))
            dist = abs(t - closest_contact)
            
            i = 0
            for idx in range(7):
                if cum_times[idx] <= t <= cum_times[idx+1]:
                    i = idx
                    break
            else:
                if t < cum_times[0]:
                    i = 0
                else:
                    i = 6
                    
            u = (t - cum_times[i]) / durations[i]
            u = np.clip(u, 0.0, 1.0)
            pos_arc = (1 - u)**2 * ground_contacts[i] + 2 * (1 - u) * u * control_points[i] + u**2 * ground_contacts[i+1]
            
            if dist < dt:
                tc = closest_contact
                j = list(cum_times).index(tc)
                if j == 0:
                    h_eff = heights[0]
                elif j == 7:
                    h_eff = heights[6]
                else:
                    h_eff = 0.5 * (heights[j-1] + heights[j])
                A = 0.32 * (h_eff / 2.8)
                v_progress = (t - (tc - dt)) / (2.0 * dt)
                w = np.sin(v_progress * np.pi)
                S_x_squash = 1.0 + A
                
                shadow_w = (1.0 - w) * (1.0 - 0.22 * (pos_arc[1] - y_ground_contact)) + w * S_x_squash
                shadow_h = (1.0 - w) * (1.0 - 0.22 * (pos_arc[1] - y_ground_contact)) + w * 1.0
                shadow_op = (1.0 - w) * max(0.05, 0.45 * (1.0 - 0.24 * (pos_arc[1] - y_ground_contact))) + w * 0.45
            else:
                h_above = pos_arc[1] - y_ground_contact
                shadow_w = max(0.32, 1.0 - 0.22 * h_above)
                shadow_h = max(0.32, 1.0 - 0.22 * h_above)
                shadow_op = max(0.05, 0.45 * (1.0 - 0.24 * h_above))
                
            pos_x = -6.0 + 12.0 * (t / total_time)
            mob.stretch_to_fit_width(0.70 * shadow_w)
            mob.stretch_to_fit_height(0.15 * shadow_h)
            mob.set_opacity(shadow_op)
            mob.move_to([pos_x, y_ground, 0.0])

        def update_dots(mob):
            t = time_tracker.get_value()
            t = np.clip(t, 0.0, total_time)
            for idx in range(8):
                if t >= cum_times[idx]:
                    mob[idx].set_fill(opacity=0.55)
                else:
                    mob[idx].set_fill(opacity=0.0)

        ball.add_updater(update_ball)
        shadow.add_updater(update_shadow)
        dots.add_updater(update_dots)

        spawn_sparks(ground_contacts[0], 0.0)

        for i in range(7):
            t_start = cum_times[i]
            t_end = cum_times[i+1]
            t_apex = 0.5 * (t_start + t_end)
            T_i = durations[i]
            
            apex_y = y_ground_contact + heights[i]
            height_label = Text(f"↑ {heights[i]:.2f} m", font="Arial", weight=BOLD, color=WHITE).scale(0.38)
            height_label.move_to([x_coords[i], apex_y + R + 0.35, 0.0])
            height_label.add_updater(lambda m, ay=apex_y: m.move_to([ball.get_x(), ay + R + 0.35, 0.0]))
            
            if i > 0:
                drop_val = heights[i-1] - heights[i]
                drop_label = Text(f"▼ {drop_val:.2f} m", font="Arial", weight=BOLD, color="#ff4500").scale(0.34)
                drop_label.next_to(height_label, RIGHT, buff=0.15)
                drop_label.add_updater(lambda m, hl=height_label: m.next_to(hl, RIGHT, buff=0.15))
            
            self.play(
                time_tracker.animate.set_value(t_apex),
                run_time=0.5 * T_i,
                rate_func=linear
            )
            
            self.add(height_label)
            if i > 0:
                self.add(drop_label)
                
            anims_p2 = [
                time_tracker.animate.set_value(t_start + 0.75 * T_i),
                FadeIn(height_label, run_time=0.15 * T_i)
            ]
            if i > 0:
                anims_p2.append(FadeIn(drop_label, run_time=0.15 * T_i))
            self.play(*anims_p2, run_time=0.25 * T_i, rate_func=linear)
            
            anims_p3 = [
                time_tracker.animate.set_value(t_end),
                FadeOut(height_label, run_time=0.15 * T_i)
            ]
            if i > 0:
                anims_p3.append(FadeOut(drop_label, run_time=0.15 * T_i))
            self.play(*anims_p3, run_time=0.25 * T_i, rate_func=linear)
            
            spawn_sparks(ground_contacts[i+1], t_end)
            
            height_label.clear_updaters()
            self.remove(height_label)
            if i > 0:
                drop_label.clear_updaters()
                self.remove(drop_label)

        ball.remove_updater(update_ball)
        shadow.remove_updater(update_shadow)
        dots.remove_updater(update_dots)
        bounce_tracker.remove_updater(update_bounce_tracker)
        gravity_arrow.clear_updaters()
        preview_arc.clear_updaters()
        
        self.remove(
            gravity_arrow,
            preview_arc,
            telemetry_bg,
            telemetry_display,
            energy_bg,
            energy_display,
            counter_display
        )
        
        logo_sparkle = get_gemini_sparkle(scale=0.7)
        logo_sparkle.move_to([6.0, -1.2, 0.0])
        
        logo_text = Text(
            "Bounces: 7",
            font="Arial",
            weight=BOLD,
            color=WHITE
        ).scale(0.52)
        logo_text.next_to(logo_sparkle, DOWN, buff=0.25)
        
        shockwave = Circle(
            radius=0.1,
            color="#00ffff",
            stroke_width=4.5,
            stroke_opacity=1.0
        )
        shockwave.move_to([6.0, y_ground, 0.0])
        self.add(shockwave)
        
        self.play(
            ReplacementTransform(ball, logo_sparkle),
            self.camera.frame.animate.move_to([6.0, -1.3, 0.0]).set(width=5.2),
            run_time=1.6,
            rate_func=ease_out_sine
        )
        
        self.play(
            shockwave.animate.scale(18.0).set_stroke(width=0.0, opacity=0.0),
            FadeIn(logo_text, shift=UP * 0.2),
            run_time=1.2
        )
        
        self.wait(2.0)
