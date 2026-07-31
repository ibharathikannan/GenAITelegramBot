import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { API_BASE } from './api-base';
import { Item, Profile } from './models';

@Injectable({ providedIn: 'root' })
export class ProfileApiService {
  private http = inject(HttpClient);

  getProfile(): Observable<Profile> {
    return this.http.get<Profile>(`${API_BASE}/api/profile`);
  }

  updateProfile(profile: Profile): Observable<Profile> {
    return this.http.put<Profile>(`${API_BASE}/api/profile`, profile);
  }

  list(collectionPath: string): Observable<Item[]> {
    return this.http.get<Item[]>(`${API_BASE}/api/${collectionPath}`);
  }

  create(collectionPath: string, item: Item): Observable<Item> {
    return this.http.post<Item>(`${API_BASE}/api/${collectionPath}`, item);
  }

  update(collectionPath: string, id: string, item: Item): Observable<Item> {
    return this.http.put<Item>(`${API_BASE}/api/${collectionPath}/${id}`, item);
  }

  delete(collectionPath: string, id: string): Observable<{ deleted: boolean }> {
    return this.http.delete<{ deleted: boolean }>(`${API_BASE}/api/${collectionPath}/${id}`);
  }
}
