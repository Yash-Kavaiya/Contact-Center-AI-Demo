import { NextRequest, NextResponse } from 'next/server';

const BACKEND_URL = process.env.BACKEND_URL || 'http://localhost:8000';

export async function GET(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url);
    const customerId = searchParams.get('customer_id');
    const limit = searchParams.get('limit') || '20';
    const offset = searchParams.get('offset') || '0';
    const days = searchParams.get('days') || '30';
    
    if (!customerId) {
      return NextResponse.json(
        { error: 'Customer ID is required' },
        { status: 400 }
      );
    }
    
    // Calculate actual limit based on offset for pagination
    const actualLimit = parseInt(limit);
    const actualOffset = parseInt(offset);
    const skipCount = actualOffset;
    
    const response = await fetch(
      `${BACKEND_URL}/api/context/customer/${customerId}/history?limit=${actualLimit + skipCount}&days=${days}`,
      {
        headers: {
          'Authorization': request.headers.get('Authorization') || '',
        },
      }
    );
    
    if (!response.ok) {
      return NextResponse.json(
        { error: 'Failed to fetch interaction history' },
        { status: response.status }
      );
    }
    
    const data = await response.json();
    
    // Apply pagination by slicing the results
    const paginatedInteractions = data.interactions.slice(skipCount, skipCount + actualLimit);
    
    return NextResponse.json({
      ...data,
      interactions: paginatedInteractions,
      pagination: {
        limit: actualLimit,
        offset: actualOffset,
        total: data.total_interactions,
        has_more: skipCount + actualLimit < data.total_interactions
      }
    });
  } catch (error) {
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}