# -*- coding: utf-8 -*-
# This file is part of pygal
#
# A python svg graph plotting library
# Copyright © 2012-2026 Kozea
#
# This library is free software: you can redistribute it and/or modify it under
# the terms of the GNU Lesser General Public License as published by the Free
# Software Foundation, either version 3 of the License, or (at your option) any
# later version.
#
# This library is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
# FOR A PARTICULAR PURPOSE.  See the GNU Lesser General Public License for more
# details.
#
# You should have received a copy of the GNU Lesser General Public License
# along with pygal. If not, see <http://www.gnu.org/licenses/>.
"""Line chart related tests"""

from __future__ import division

from datetime import datetime
from math import cos, sin

import pytest

from pygal import XY, DateTimeLine, Line
from pygal.test.utils import texts


def test_simple_line():
    """Simple line test"""
    line = Line()
    rng = range(-30, 31, 5)
    line.add('test1', [cos(x / 10) for x in rng])
    line.add('test2', [sin(x / 10) for x in rng])
    line.add('test3', [cos(x / 10) - sin(x / 10) for x in rng])
    line.x_labels = map(str, rng)
    line.title = "cos sin and cos - sin"
    q = line.render_pyquery()
    assert len(q(".axis.x")) == 1
    assert len(q(".axis.y")) == 1
    assert len(q(".plot .series path")) == 3
    assert len(q(".legend")) == 3
    assert len(q(".x.axis .guides")) == 13
    assert len(q(".y.axis .guides")) == 13
    assert len(q(".dots")) == 3 * 13
    assert q(".axis.x text").map(texts) == [
        '-30', '-25', '-20', '-15', '-10', '-5', '0', '5', '10', '15', '20',
        '25', '30'
    ]
    assert q(".axis.y text").map(texts) == [
        '-1.2', '-1', '-0.8', '-0.6', '-0.4', '-0.2', '0', '0.2', '0.4', '0.6',
        '0.8', '1', '1.2'
    ]
    assert q(".title").text() == 'cos sin and cos - sin'
    assert q(".legend text").map(texts) == ['test1', 'test2', 'test3']


def test_line():
    """Another simple line test"""
    line = Line()
    rng = [8, 12, 23, 73, 39, 57]
    line.add('Single serie', rng)
    line.title = "One serie"
    q = line.render_pyquery()
    assert len(q(".axis.x")) == 0
    assert len(q(".axis.y")) == 1
    assert len(q(".plot .series path")) == 1
    assert len(q(".x.axis .guides")) == 0
    assert len(q(".y.axis .guides")) == 7


@pytest.mark.parametrize('fill', [True, False])
def test_interrupted_datetime_line_paths(fill):
    """A gap separates paths and each filled path returns to the baseline."""
    baseline = 5
    chart = DateTimeLine(zero=baseline)
    days = [datetime(2024, 1, day) for day in range(1, 12)]
    first = [(days[1], 8), (days[2], 12)]
    middle = [(days[5], 3), (days[6], 9)]
    last = [(days[8], 10), (days[9], 7)]
    data = ([(days[0], None)] + first + [(days[3], None), (days[4], None)]
            + middle + [(days[7], None)] + last + [(days[10], None)])
    chart.add('Observations', data, fill=fill, allow_interruptions=True)

    # Draw the expected outlines explicitly on the same axes.
    for segment in (first, middle, last):
        outline = segment
        if fill:
            start = (segment[0][0], baseline)
            end = (segment[-1][0], baseline)
            outline = [start] + segment + [end]
        chart.add('Expected outline', outline)

    q = chart.render_pyquery()
    paths = [path.get('d') for path in q('.serie-0 .line')]
    outlines = [q(f'.serie-{i} .line').attr('d') for i in (1, 2, 3)]
    assert paths == outlines


def test_interrupted_logarithmic_area():
    """A gap between positive readings must survive the log projection."""
    chart = XY(logarithmic=True, zero=1, range=(1, 100))
    chart.add('Observations', [(1, 2), (2, 8), (3, 0), (4, None),
                               (5, -1), (6, 20), (7, 50)],
              fill=True, allow_interruptions=True)
    chart.add('First outline', [(1, 1), (1, 2), (2, 8), (2, 1)])
    chart.add('Last outline', [(6, 1), (6, 20), (7, 50), (7, 1)])

    q = chart.render_pyquery()
    paths = [path.get('d') for path in q('.serie-0 .line')]
    assert paths == [q('.serie-1 .line').attr('d'), q('.serie-2 .line').attr('d')]


def test_filled_datetime_line_connects_across_gaps_by_default():
    """With interruptions disabled, one area spans the missing reading."""
    chart = DateTimeLine(zero=5)
    first, gap, last = (datetime(2024, 1, day) for day in (1, 2, 3))
    chart.add('Observations', [(first, 9), (gap, None), (last, 3)], fill=True)
    chart.add('Expected outline', [(first, 5), (first, 9), (last, 3), (last, 5)])
    q = chart.render_pyquery()
    paths = [path.get('d') for path in q('.serie-0 .line')]
    assert paths == [q('.serie-1 .line').attr('d')]


def test_one_dot():
    """Line test with an unique value"""
    line = Line()
    line.add('one dot', [12])
    line.x_labels = ['one']
    q = line.render_pyquery()
    assert len(q(".axis.x")) == 1
    assert len(q(".axis.y")) == 1
    assert len(q(".y.axis .guides")) == 1


def test_no_dot():
    """Line test with an empty serie"""
    line = Line()
    line.add('no dot', [])
    q = line.render_pyquery()
    assert q(".text-overlay text").text() == 'No data'


def test_no_dot_at_all():
    """Line test with no value"""
    q = Line().render_pyquery()
    assert q(".text-overlay text").text() == 'No data'


def test_not_equal_x_labels():
    """Test x_labels"""
    line = Line()
    line.add('test1', range(100))
    line.truncate_label = -1
    line.x_labels = map(str, range(11))
    q = line.render_pyquery()
    assert len(q(".dots")) == 100
    assert len(q(".axis.x")) == 1
    assert q(".axis.x text").map(texts) == [
        '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10'
    ]


def test_int_x_labels():
    """Test x_labels"""
    line = Line()
    line.add('test1', range(100))
    line.truncate_label = -1
    line.x_labels = list(range(11))
    q = line.render_pyquery()
    assert len(q(".dots")) == 100
    assert len(q(".axis.x")) == 1
    assert q(".axis.x text").map(texts) == [
        '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10'
    ]


def test_only_major_dots_every():
    """Test major dots"""
    line = Line(show_only_major_dots=True, x_labels_major_every=3)
    line.add('test', range(12))
    line.x_labels = map(str, range(12))
    q = line.render_pyquery()
    assert len(q(".dots")) == 4


def test_only_major_dots_no_labels():
    """Test major dots with no labels"""
    line = Line(show_only_major_dots=True)
    line.add('test', range(12))
    q = line.render_pyquery()
    assert len(q(".dots")) == 12


def test_only_major_dots_count():
    """Test major dots with a major label count"""
    line = Line(show_only_major_dots=True)
    line.add('test', range(12))
    line.x_labels = map(str, range(12))
    line.x_labels_major_count = 2
    q = line.render_pyquery()
    assert len(q(".dots")) == 2


def test_only_major_dots():
    """Test major dots with specified major labels"""
    line = Line(show_only_major_dots=True, )
    line.add('test', range(12))
    line.x_labels = map(str, range(12))
    line.x_labels_major = ['1', '5', '11']
    q = line.render_pyquery()
    assert len(q(".dots")) == 3


def test_line_secondary():
    """Test line with a secondary serie"""
    line = Line()
    rng = [8, 12, 23, 73, 39, 57]
    line.add('First serie', rng)
    line.add('Secondary serie', map(lambda x: x * 2, rng), secondary=True)
    line.title = "One serie"
    q = line.render_pyquery()
    assert len(q(".axis.x")) == 0
    assert len(q(".axis.y")) == 1
    assert len(q(".plot .series path")) == 2
    assert len(q(".x.axis .guides")) == 0
    assert len(q(".y.axis .guides")) == 7
