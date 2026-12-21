import { ComponentFixture, TestBed } from '@angular/core/testing';

import { PreviousCases } from './previous-cases';

describe('PreviousCases', () => {
  let component: PreviousCases;
  let fixture: ComponentFixture<PreviousCases>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [PreviousCases],
    }).compileComponents();

    fixture = TestBed.createComponent(PreviousCases);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
