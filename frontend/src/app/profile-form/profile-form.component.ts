import { Component, OnInit, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ProfileApiService } from '../profile-api.service';
import { Profile } from '../models';

const EMPTY_PROFILE: Profile = {
  name: '',
  title: '',
  subtitle: '',
  location: '',
  tagline: '',
  contact: { email: '', phone: '' },
};

@Component({
  selector: 'app-profile-form',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './profile-form.component.html',
  styleUrl: './profile-form.component.css',
})
export class ProfileFormComponent implements OnInit {
  profile: Profile = { ...EMPTY_PROFILE, contact: { ...EMPTY_PROFILE.contact } };
  saving = signal(false);
  savedMessage = signal('');

  constructor(private api: ProfileApiService) {}

  ngOnInit(): void {
    this.api.getProfile().subscribe((profile) => {
      if (profile && profile.name) {
        this.profile = { ...EMPTY_PROFILE, ...profile, contact: { ...EMPTY_PROFILE.contact, ...profile.contact } };
      }
    });
  }

  save(): void {
    this.saving.set(true);
    this.savedMessage.set('');
    this.api.updateProfile(this.profile).subscribe({
      next: () => {
        this.saving.set(false);
        this.savedMessage.set('Saved');
        setTimeout(() => this.savedMessage.set(''), 2000);
      },
      error: () => {
        this.saving.set(false);
        this.savedMessage.set('Failed to save');
      },
    });
  }
}
